"""MCP server: tool functions, packaging entry point, and a real stdio round trip.

The tool-function and packaging tests run without the optional ``mcp`` dependency.
The protocol tests are skipped when it is not installed.
"""

from __future__ import annotations

import asyncio
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parent.parent
SAMPLE = "The GPU is the weapon; support gems consume VRAM."

try:
    from mcp.server.mcpserver import MCPServer  # noqa: F401

    HAVE_MCP = True
except ImportError:  # pragma: no cover
    HAVE_MCP = False

if sys.version_info >= (3, 11):
    import tomllib
else:  # pragma: no cover
    tomllib = None


class ToolFunctionTests(unittest.TestCase):
    def test_summary_omits_raw_input_by_default(self) -> None:
        from semantic_compiler.mcp_server import compile_summary

        summary = compile_summary(SAMPLE)
        self.assertEqual(summary["schema"], "summary_v1")
        for key in ("raw_input", "normalized_input", "forward_text"):
            self.assertNotIn(key, summary)
        json.dumps(summary)

    def test_summary_includes_raw_input_only_on_opt_in(self) -> None:
        from semantic_compiler.mcp_server import compile_summary

        summary = compile_summary(SAMPLE, include_raw_input=True)
        self.assertEqual(summary["raw_input"], SAMPLE)

    def test_matches_public_api(self) -> None:
        from semantic_compiler.api import compile_json
        from semantic_compiler.mcp_server import compile_summary

        self.assertEqual(compile_summary(SAMPLE, mode="auto"), compile_json(SAMPLE, mode="auto"))

    def test_unknown_mode_raises(self) -> None:
        from semantic_compiler.mcp_server import compile_summary

        with self.assertRaises(ValueError):
            compile_summary(SAMPLE, mode="FOO")

    def test_input_limit_is_enforced_and_configurable(self) -> None:
        from semantic_compiler.mcp_server import MAX_INPUT_ENV, compile_summary, server_info

        with mock.patch.dict(os.environ, {MAX_INPUT_ENV: "10"}):
            with self.assertRaises(ValueError):
                compile_summary("x" * 11)
            self.assertEqual(server_info()["max_input_chars"], 10)
        with mock.patch.dict(os.environ, {MAX_INPUT_ENV: "junk"}):
            self.assertEqual(server_info()["max_input_chars"], 100_000)

    def test_non_string_input_raises(self) -> None:
        from semantic_compiler.mcp_server import compile_summary

        with self.assertRaises(ValueError):
            compile_summary(123)  # type: ignore[arg-type]

    def test_server_info_has_no_input_or_secrets(self) -> None:
        import semantic_compiler
        from semantic_compiler.mcp_server import server_info

        info = server_info()
        self.assertEqual(info["kernel_version"], semantic_compiler.__version__)
        self.assertIn("AUTO", info["modes"])
        self.assertIs(info["calibrated_scores"], False)


class ImportAndPackagingTests(unittest.TestCase):
    def test_module_import_does_not_import_mcp(self) -> None:
        code = "import sys, semantic_compiler.mcp_server; sys.exit(1 if 'mcp' in sys.modules else 0)"
        done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)

    @unittest.skipIf(tomllib is None, "tomllib requires Python 3.11+")
    def test_console_script_and_extra_are_declared(self) -> None:
        project = tomllib.loads((REPO / "pyproject.toml").read_text())["project"]
        self.assertEqual(project["scripts"]["semantic-compiler-mcp"], "semantic_compiler.mcp_server:main")
        self.assertTrue(any(dep.startswith("mcp") for dep in project["optional-dependencies"]["mcp"]))
        self.assertFalse(any(dep.startswith("mcp") for dep in project["dependencies"]), "mcp must stay optional")

    def test_entry_point_target_is_callable(self) -> None:
        from semantic_compiler.mcp_server import main

        self.assertTrue(callable(main))

    def test_missing_mcp_gives_install_hint_and_exit_2(self) -> None:
        from semantic_compiler import mcp_server

        with mock.patch.dict(sys.modules, {"mcp": None, "mcp.server": None, "mcp.server.mcpserver": None}):
            with mock.patch("sys.stderr") as err:
                self.assertEqual(mcp_server.main([]), 2)
        written = "".join(call.args[0] for call in err.write.call_args_list)
        self.assertIn("semantic-compiler-kernel[mcp]", written)


class AssessSystemTests(unittest.TestCase):
    TEXT = "An LLM agent that calls tools. There is no sandbox and no rate limits."

    def test_returns_organ_assessment_v1_and_finds_the_stated_gaps(self) -> None:
        from semantic_compiler.mcp_server import assess_system

        result = assess_system(self.TEXT)
        self.assertEqual(result["schema"], "organ_assessment_v1")
        self.assertFalse(result["calibrated"])
        organs = {o["organ_id"]: o["status"] for o in result["assessments"][0]["organs"]}
        self.assertEqual(organs["tool_sandbox"], "ABSENT_CONFIRMED")
        self.assertEqual(organs["budget_supervisor"], "ABSENT_CONFIRMED")

    def test_input_limit_is_shared_with_compile_summary(self) -> None:
        from semantic_compiler.mcp_server import MAX_INPUT_ENV, assess_system

        with mock.patch.dict(os.environ, {MAX_INPUT_ENV: "10"}):
            with self.assertRaises(ValueError):
                assess_system("x" * 11)

    def test_bad_inputs_raise_value_error(self) -> None:
        from semantic_compiler.mcp_server import assess_system

        with self.assertRaises(ValueError):
            assess_system(123)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            assess_system(self.TEXT, family="nope")

    def test_result_does_not_echo_more_than_short_excerpts(self) -> None:
        from semantic_compiler.mcp_server import assess_system

        long_text = self.TEXT + " " + ("filler sentence about nothing. " * 400)
        blob = repr(assess_system(long_text))
        self.assertLess(len(blob), 40_000)
        self.assertNotIn("filler sentence about nothing. filler sentence about nothing.", blob)


_AUDIT_PATHS: list[str] = []
_AUDIT_HOOK_INSTALLED = False
_AUDIT_RECORDING = False
_MUTATING_AUDIT_EVENTS = frozenset(
    {
        "os.mkdir",
        "os.remove",
        "os.rmdir",
        "os.replace",
        "os.rename",
        "shutil.copyfile",
        "shutil.move",
        "shutil.copytree",
    }
)


def _audit_hook(event: str, args: tuple) -> None:
    if not _AUDIT_RECORDING:
        return
    if event == "open":
        path = args[0]
        flags = args[2] if len(args) > 2 else 0
        if isinstance(path, str) and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND):
            _AUDIT_PATHS.append(path)
    elif event in _MUTATING_AUDIT_EVENTS:
        _AUDIT_PATHS.extend(a for a in args if isinstance(a, str))


def _start_audit_recording() -> None:
    global _AUDIT_HOOK_INSTALLED, _AUDIT_RECORDING
    if not _AUDIT_HOOK_INSTALLED:
        sys.addaudithook(_audit_hook)
        _AUDIT_HOOK_INSTALLED = True
    del _AUDIT_PATHS[:]
    _AUDIT_RECORDING = True


def _stop_audit_recording() -> None:
    global _AUDIT_RECORDING
    _AUDIT_RECORDING = False


def _paths_under_repo() -> list[str]:
    hits = []
    for path in _AUDIT_PATHS:
        try:
            resolved = Path(path).resolve()
        except OSError:
            continue
        if resolved == REPO or REPO in resolved.parents:
            hits.append(path)
    return hits


class ReadOnlyCacheContractTests(unittest.TestCase):
    """compile_summary is annotated readOnlyHint: the compile path must not write under the repo.

    The only disk write on the compile path is the template sidecar cache, which by
    default lives in a private per-user directory under the system temp directory
    (or SEMANTIC_COMPILER_CACHE_DIR). These tests pin that contract.
    """

    def test_compile_summary_writes_nothing_under_repo_with_cold_cache(self) -> None:
        import tempfile

        from semantic_compiler.expansion.elevator import get_default_elevator
        from semantic_compiler.expansion.registry import loader
        from semantic_compiler.mcp_server import compile_summary

        # Warm every import the compile path touches so module bytecode writes
        # (a source-tree artifact, not tool behavior) stay outside the recorded window.
        compile_summary(SAMPLE)

        with tempfile.TemporaryDirectory() as cache_dir:
            with mock.patch.dict(os.environ, {loader._CACHE_DIR_ENV: cache_dir}):
                get_default_elevator().invalidate()
                with loader._MEM_CACHE_LOCK:
                    loader._MEM_CACHE.clear()
                _start_audit_recording()
                try:
                    result = compile_summary(SAMPLE)
                finally:
                    _stop_audit_recording()
            self.assertEqual(result["schema"], "summary_v1")
            # Non-vacuity: the hook recorded activity and the cold cache really
            # was written, into the sanctioned dir.
            self.assertTrue(list(_AUDIT_PATHS), "audit hook recorded nothing; the test proved nothing")
            self.assertTrue(
                list(Path(cache_dir).glob("semantic_compiler_templates_v*.json")),
                "cold-cache sidecar was not written; the test proved nothing",
            )
            self.assertEqual(
                _paths_under_repo(),
                [],
                "compile_summary wrote under the repo tree with a cold cache",
            )

    def test_default_sidecar_cache_root_is_under_system_tempdir(self) -> None:
        import tempfile

        from semantic_compiler.expansion.registry import loader

        ambient = {k: v for k, v in os.environ.items() if k != loader._CACHE_DIR_ENV}
        with mock.patch.dict(os.environ, ambient, clear=True):
            root = loader._sidecar_cache_root()
        self.assertTrue(root.is_relative_to(Path(tempfile.gettempdir())))


@unittest.skipUnless(HAVE_MCP, "mcp package not installed")
class ProtocolTests(unittest.TestCase):
    def test_in_memory_round_trip(self) -> None:
        from mcp import Client
        from semantic_compiler.mcp_server import build_server

        async def run() -> tuple[list[str], dict]:
            async with Client(build_server()) as client:
                tools = await client.list_tools()
                result = await client.call_tool("compile_summary", {"text": SAMPLE})
                return sorted(t.name for t in tools.tools), result.structured_content

        names, summary = asyncio.run(run())
        self.assertEqual(names, ["assess_system", "compile_summary", "server_info"])
        self.assertEqual(summary["schema"], "summary_v1")
        self.assertNotIn("raw_input", summary)

    def test_assess_system_over_protocol_and_bad_family_is_a_tool_error(self) -> None:
        from mcp import Client
        from semantic_compiler.mcp_server import build_server

        async def run() -> tuple[dict, bool]:
            async with Client(build_server()) as client:
                good = await client.call_tool("assess_system", {"text": AssessSystemTests.TEXT})
                bad = await client.call_tool("assess_system", {"text": "x", "family": "nope"})
                return good.structured_content, bool(bad.is_error)

        good, bad_is_error = asyncio.run(run())
        self.assertEqual(good["schema"], "organ_assessment_v1")
        self.assertTrue(bad_is_error)

    def test_bad_mode_is_a_tool_error_not_a_crash(self) -> None:
        from mcp import Client
        from semantic_compiler.mcp_server import build_server

        async def run():
            async with Client(build_server()) as client:
                bad = await client.call_tool("compile_summary", {"text": SAMPLE, "mode": "FOO"})
                good = await client.call_tool("server_info", {})
                return bad, good

        bad, good = asyncio.run(run())
        self.assertTrue(bad.is_error)
        self.assertIn("FOO", bad.content[0].text)  # the model can read why
        self.assertFalse(good.is_error)

    def test_stdio_subprocess_keeps_stdout_clean_json_rpc(self) -> None:
        """The same raw JSON-RPC handshake any client performs; stdout must carry only JSON-RPC."""
        script = REPO / "scripts" / "mcp_smoke.py"
        done = subprocess.run(
            [sys.executable, str(script), "--", sys.executable, "-m", "semantic_compiler.mcp_server"],
            capture_output=True, text=True, timeout=120,
        )
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("OK: initialize", done.stdout)


if __name__ == "__main__":
    unittest.main()

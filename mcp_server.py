"""MCP server for the Semantic Compiler (stdio by default, streamable HTTP optional).

Exposes the compact ``summary_v1`` API (``semantic_compiler.api.compile_json``) as
MCP tools. Raw input, normalized input and ``forward_text`` are omitted from results
unless the caller passes ``include_raw_input=true``.

All three tools are annotated ``readOnlyHint: true``. The compile path's only disk
write is the template sidecar cache, which lives in a private per-user directory
under the system temp directory (or ``SEMANTIC_COMPILER_CACHE_DIR``) and is never
written under the repository or install tree; ``assess_system`` and ``server_info``
do no I/O.

Run:
    semantic-compiler-mcp                       # stdio (Claude Desktop, Cursor, ...)
    semantic-compiler-mcp --transport streamable-http --port 8000   # 127.0.0.1 only

Requires the optional ``mcp`` extra; see ``docs/INSTALL_MCP.md`` for source installation.
The ``mcp`` package is imported lazily so ``import semantic_compiler.mcp_server``
works (and is checked by the distribution verifier) without it.

The compiler's output is a structural reading of the text, not a calibrated
judgement; ``summary_v1`` carries ``score_provenance`` with ``calibrated: false``.
"""

from __future__ import annotations

import argparse
import functools
import os
import sys
from typing import Any, Optional, Sequence

from semantic_compiler.api import SUMMARY_SCHEMA, compile_json
from semantic_compiler.core.types import CompilerMode
from semantic_compiler.expansion.organs import FAMILIES, assess_system as _assess_system

SERVER_NAME = "semantic-compiler"
MAX_INPUT_ENV = "SC_MCP_MAX_INPUT_CHARS"
DEFAULT_MAX_INPUT_CHARS = 100_000
_LOOPBACK = {"127.0.0.1", "localhost", "::1"}
_INSTRUCTIONS = (
    "Compiles text with the Reflexion Semantic Compiler and returns a compact "
    "summary_v1 record (decision, scores with provenance, unknowns, contradictions, "
    "next questions). Raw input is not echoed unless include_raw_input is true. "
    "Scores are not calibrated. assess_system reads a description of a system and reports which "
    "functional components (organs) it has, lacks or contradicts, from lexical evidence only: a "
    "silent text is unobserved, not proof of absence."
)
_COMPILE_DESCRIPTION = (
    "Compile text with the Semantic Compiler and return a compact summary_v1 record. "
    "mode is AUTO (default) or a compiler mode name listed by server_info. The raw input "
    "is omitted from the result unless include_raw_input is true."
)
_ASSESS_DESCRIPTION = (
    "Assess a described system for missing and contradictory organs (sandbox, permission gate, budget "
    "supervisor, audit log, rollback, KV eviction, admission control, ...) against a reference catalog, "
    "with ontology pathology risks and treatments. family is AUTO or one of: "
    + ", ".join(sorted(FAMILIES))
    + ". Lexical evidence only; MISSING means unobserved, ABSENT_CONFIRMED means the text says so."
)
_INFO_DESCRIPTION = "Kernel version, summary schema, valid modes and input limit. Contains no input text or secrets."


def _max_input_chars() -> int:
    raw = os.environ.get(MAX_INPUT_ENV)
    if raw is None:
        return DEFAULT_MAX_INPUT_CHARS
    try:
        value = int(raw)
    except ValueError:
        return DEFAULT_MAX_INPUT_CHARS
    return value if value > 0 else DEFAULT_MAX_INPUT_CHARS


def compile_summary(text: str, mode: str = "AUTO", include_raw_input: bool = False) -> dict[str, Any]:
    """Compile text with the Semantic Compiler and return a compact summary_v1 record.

    mode is AUTO or a compiler mode name (see server_info). The raw input is omitted
    from the result unless include_raw_input is true.
    """
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    limit = _max_input_chars()
    if len(text) > limit:
        raise ValueError(f"text is {len(text)} characters; the limit is {limit} (set {MAX_INPUT_ENV} to change it)")
    return compile_json(text, mode=mode, include_raw_input=include_raw_input)


def assess_system(text: str, family: str = "AUTO") -> dict[str, Any]:
    """Assess a described system for missing and contradictory organs (organ_assessment_v1)."""
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    limit = _max_input_chars()
    if len(text) > limit:
        raise ValueError(f"text is {len(text)} characters; the limit is {limit} (set {MAX_INPUT_ENV} to change it)")
    return _assess_system(text, family=family)


def server_info() -> dict[str, Any]:
    """Static server facts. Contains no input text and no secrets."""
    import semantic_compiler

    return {
        "server": SERVER_NAME,
        "kernel_version": semantic_compiler.__version__,
        "summary_schema": SUMMARY_SCHEMA,
        "modes": [m.name for m in CompilerMode],
        "max_input_chars": _max_input_chars(),
        "calibrated_scores": False,
        "organ_families": sorted(FAMILIES),
    }


def build_server() -> Any:
    """Create the MCP server object. Imports ``mcp`` here, not at module import."""
    try:
        from mcp.server.mcpserver import MCPServer
        from mcp.server.mcpserver.exceptions import ToolError
    except ImportError as exc:  # pragma: no cover - exercised via main() in tests
        raise RuntimeError(
            "The MCP server needs the 'mcp' package (2.x). Install it with: "
            "pip install 'semantic-compiler-kernel[mcp] @ "
            "git+https://github.com/Shaximus/semantic_compiler_kernel'"
        ) from exc

    import semantic_compiler

    def user_errors(fn: Any) -> Any:
        """Report ValueError as a tool error the model can read, not a logged crash."""

        @functools.wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            try:
                return fn(*args, **kwargs)
            except ValueError as exc:
                raise ToolError(str(exc)) from None

        return wrapper

    server = MCPServer(SERVER_NAME, instructions=_INSTRUCTIONS, version=semantic_compiler.__version__)
    read_only = {"readOnlyHint": True, "idempotentHint": True, "openWorldHint": False}
    server.tool(description=_COMPILE_DESCRIPTION, annotations=read_only)(user_errors(compile_summary))
    server.tool(description=_ASSESS_DESCRIPTION, annotations=read_only)(user_errors(assess_system))
    server.tool(description=_INFO_DESCRIPTION, annotations=read_only)(user_errors(server_info))
    return server


def _parse_args(argv: Optional[Sequence[str]]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="semantic-compiler-mcp", description=__doc__.split("\n\n")[0])
    parser.add_argument("--transport", choices=("stdio", "streamable-http"), default="stdio")
    parser.add_argument("--host", default="127.0.0.1", help="streamable-http bind address (default: loopback only)")
    parser.add_argument("--port", type=int, default=8000, help="streamable-http port (default: 8000)")
    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = _parse_args(argv)
    try:
        server = build_server()
    except RuntimeError as exc:
        print(f"semantic-compiler-mcp: {exc}", file=sys.stderr)
        return 2
    if args.transport == "stdio":
        server.run("stdio")
        return 0
    if args.host not in _LOOPBACK:
        print(
            f"semantic-compiler-mcp: WARNING binding {args.host}: this transport has no "
            "authentication. Put it behind your own authenticating proxy.",
            file=sys.stderr,
        )
    server.run("streamable-http", host=args.host, port=args.port)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())

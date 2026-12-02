"""Exercise the terminal interface as a subprocess, including its output contract."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest

import semantic_compiler


class CliTests(unittest.TestCase):
    def run_cli(self, *args, stdin=None, env=None):
        return subprocess.run(
            [sys.executable, "-m", "semantic_compiler.cli", *args],
            input=stdin, capture_output=True, text=True, timeout=30,
            env={**os.environ, **(env or {})},
        )

    def test_argument_and_stdin_produce_the_same_json(self):
        sample = "PagedAttention uses a block table."
        argument = self.run_cli("--text", sample)
        piped = self.run_cli(stdin=sample)
        self.assertEqual(argument.returncode, 0, argument.stderr)
        self.assertEqual(piped.returncode, 0, piped.stderr)
        a, b = json.loads(argument.stdout), json.loads(piped.stdout)
        self.assertEqual(a, b)
        self.assertEqual(a["schema"], "summary_v1")
        self.assertIn("decision", a)
        self.assertNotIn("raw_input", a)
        self.assertNotIn("forward_text", a)

    def test_raw_input_requires_opt_in(self):
        done = self.run_cli("--text", "sample", "--include-raw-input")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(json.loads(done.stdout)["raw_input"], "sample")

    def test_bad_mode_is_stderr_and_nonzero(self):
        done = self.run_cli("--text", "sample", "--mode", "INVALID")
        self.assertEqual(done.returncode, 2)
        self.assertEqual(done.stdout, "")
        self.assertIn("INVALID", done.stderr)

    def test_oversize_stdin_is_bounded_and_rejected(self):
        done = self.run_cli(stdin="x" * 1000, env={"SC_MCP_MAX_INPUT_CHARS": "10"})
        self.assertEqual(done.returncode, 2)
        self.assertEqual(done.stdout, "")
        self.assertIn("11 characters", done.stderr)

    def test_version_matches_the_installed_kernel(self):
        done = self.run_cli("--version")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.strip(), semantic_compiler.__version__)


if __name__ == "__main__":
    unittest.main()

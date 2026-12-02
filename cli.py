"""Compile text from an argument or standard input into a compact JSON summary."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Optional, Sequence

from semantic_compiler import __version__
from semantic_compiler.mcp_server import compile_summary, server_info


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="semantic-compiler",
        description="Compile local text into summary_v1 JSON. Scores are uncalibrated.",
    )
    parser.add_argument("--text", help="text to compile; otherwise read standard input")
    parser.add_argument("--mode", default="AUTO", help="compiler mode (default: AUTO)")
    parser.add_argument("--include-raw-input", action="store_true", help="include source text in the output")
    parser.add_argument("--version", action="version", version=__version__)
    args = parser.parse_args(argv)
    if args.text is None:
        if sys.stdin.isatty():
            parser.error("provide --text or pipe text on standard input")
        # Read only enough to detect an oversized input, including for unbounded pipes.
        text = sys.stdin.read(server_info()["max_input_chars"] + 1)
    else:
        text = args.text
    try:
        result = compile_summary(text, mode=args.mode, include_raw_input=args.include_raw_input)
    except ValueError as exc:
        print(f"semantic-compiler: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

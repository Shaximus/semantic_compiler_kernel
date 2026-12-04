#!/usr/bin/env python3
"""Check an installed Semantic Compiler MCP server over stdio, using only the stdlib.

Starts the server, sends ``initialize``, ``notifications/initialized``, ``tools/list`` and
a ``tools/call`` as newline-delimited JSON-RPC, and prints each exchange.

Usage:
    python scripts/mcp_smoke.py [--protocol 2024-11-05] [-- CMD ARG...]

Without CMD it runs ``<this python> -m semantic_compiler.mcp_server``. Exit status 0 only if
the handshake succeeds, all three tools are listed, ``compile_summary`` returns a ``summary_v1``
record without ``raw_input``, and ``assess_system`` returns an ``organ_assessment_v1`` record.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys

SAMPLE = "The GPU is the weapon; support gems consume VRAM."


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--protocol", default="2025-06-18")
    parser.add_argument("cmd", nargs="*")
    args = parser.parse_args()
    cmd = args.cmd or [sys.executable, "-m", "semantic_compiler.mcp_server"]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)

    def send(message: dict) -> None:
        print(f">>> {json.dumps(message)[:300]}")
        proc.stdin.write(json.dumps(message) + "\n")
        proc.stdin.flush()

    def receive() -> dict:
        line = proc.stdout.readline()
        if not line:
            raise SystemExit("server closed stdout before replying")
        reply = json.loads(line)
        print(f"<<< {line.strip()[:600]}")
        return reply

    try:
        send({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
            "protocolVersion": args.protocol, "capabilities": {},
            "clientInfo": {"name": "mcp_smoke", "version": "0"}}})
        init = receive()
        assert "result" in init, init
        send({"jsonrpc": "2.0", "method": "notifications/initialized"})
        send({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = sorted(t["name"] for t in receive()["result"]["tools"])
        assert names == ["assess_system", "compile_summary", "server_info"], names
        send({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
              "params": {"name": "compile_summary", "arguments": {"text": SAMPLE}}})
        result = receive()["result"]
        assert not result.get("isError"), result
        summary = result["structuredContent"]
        assert summary["schema"] == "summary_v1", summary.get("schema")
        assert "raw_input" not in summary and "forward_text" not in summary
        send({"jsonrpc": "2.0", "id": 4, "method": "tools/call",
              "params": {"name": "assess_system", "arguments": {"text": "An LLM agent that calls tools. There is no sandbox."}}})
        organ = receive()["result"]
        assert not organ.get("isError"), organ
        assert organ["structuredContent"]["schema"] == "organ_assessment_v1"
        print(f"OK: initialize, tools/list {names}, tools/call decision={summary['decision']}, assess_system ok")
        return 0
    finally:
        proc.stdin.close()
        proc.terminate()
        proc.wait(timeout=10)


if __name__ == "__main__":
    raise SystemExit(main())

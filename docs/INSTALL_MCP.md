# Install the Semantic Compiler as an MCP server

`semantic-compiler-mcp` runs the Semantic Compiler locally and exposes it to any MCP client (Claude Desktop, Cursor, or any other) over stdio. Nothing leaves your machine: it is a local process, not a hosted service.

This is the open-source local server (AGPL-3.0-or-later, see [LICENSE](../LICENSE); closed-stack use needs a [commercial licence](../COMMERCIAL_LICENSE.md)). It is not the hosted Edge Brain API / Remote MCP key mentioned in the README's support section.

## Tools

| Tool | What it does |
|---|---|
| `compile_summary(text, mode="AUTO", include_raw_input=false)` | Compiles `text` and returns the compact `summary_v1` record from `semantic_compiler.api`: decision, scores with provenance, unknowns, contradictions, category errors, next questions. The raw input, normalized input and `forward_text` are omitted unless `include_raw_input` is true. `unknowns`, `next_questions` and `compiler_warnings` can still carry excerpts of up to 200 characters. |
| `server_info()` | Kernel version, summary schema, valid modes, input limit. No input text, no secrets. |

Scores are not calibrated (`score_provenance.calibrated` is `false`). Treat the output as a structural reading of the text, not a verdict.

Input is limited to 100,000 characters per call; set `SC_MCP_MAX_INPUT_CHARS` to change it.

## Requirements

Python 3.10 or newer. The server needs the optional `mcp` extra (the MCP Python SDK, 2.x), so the plain `pip install semantic-compiler-kernel` stays small for on-device use.

## Install

With [uv](https://docs.astral.sh/uv/) (no manual install, nothing left in your global Python):

```bash
uvx --from 'semantic-compiler-kernel[mcp] @ git+https://github.com/Shaximus/semantic_compiler_kernel' semantic-compiler-mcp
```

With pip, in a virtual environment:

```bash
python -m venv .venv && source .venv/bin/activate
pip install 'semantic-compiler-kernel[mcp] @ git+https://github.com/Shaximus/semantic_compiler_kernel'
semantic-compiler-mcp --help
```

From a checkout:

```bash
git clone https://github.com/Shaximus/semantic_compiler_kernel.git
cd semantic_compiler_kernel
pip install '.[mcp]'
```

Pin a reviewed commit by appending `@<commit-sha>` to the git URL. The package is not published to PyPI.

Check the install without any client:

```bash
python scripts/mcp_smoke.py            # from a checkout, with the package installed
```

It starts the server, performs `initialize`, `tools/list` and a `tools/call`, and prints `OK:` on success.

## Client configuration

### Claude Desktop

Edit `claude_desktop_config.json` (Settings → Developer → Edit Config), then restart Claude Desktop:

```json
{
  "mcpServers": {
    "semantic-compiler": {
      "command": "uvx",
      "args": [
        "--from",
        "semantic-compiler-kernel[mcp] @ git+https://github.com/Shaximus/semantic_compiler_kernel",
        "semantic-compiler-mcp"
      ]
    }
  }
}
```

### Cursor

Add the same block to `~/.cursor/mcp.json` (all projects) or `.cursor/mcp.json` (one project):

```json
{
  "mcpServers": {
    "semantic-compiler": {
      "command": "uvx",
      "args": [
        "--from",
        "semantic-compiler-kernel[mcp] @ git+https://github.com/Shaximus/semantic_compiler_kernel",
        "semantic-compiler-mcp"
      ]
    }
  }
}
```

### Any other MCP client (stdio)

Command: `uvx`
Arguments: `--from "semantic-compiler-kernel[mcp] @ git+https://github.com/Shaximus/semantic_compiler_kernel" semantic-compiler-mcp`

If you installed with pip into a virtual environment, use the absolute path to that environment's `semantic-compiler-mcp` as the command and no arguments.

### Streamable HTTP (optional)

```bash
semantic-compiler-mcp --transport streamable-http --port 8000
```

This listens on `127.0.0.1` only, with no authentication. Binding another address prints a warning: put your own authenticating proxy in front of it. If you run a modified version as a network service for other people, AGPL-3.0 section 13 requires you to offer them the source.

## Licence check (off by default)

By default the server needs no licence key and makes no network request. If you were issued an AI Privacy Shield licence key and want the server to check it, set:

```bash
export SC_MCP_REQUIRE_LICENSE=1
export SC_MCP_LICENSE_KEY=XXXXX-XXXXX-XXXXX-XXXXX
```

(in Claude Desktop or Cursor, put them in the server's `"env"` block). With the check on, `compile_summary` is refused unless Reflexion's licence endpoint (`https://license.reflexionsoftware.com/verify-license`, override with `SC_MCP_LICENSE_URL`) accepts the key. `server_info` always answers and reports the licence state, never the key.

- The key and a random per-install id are sent to that endpoint. The endpoint counts the id against the licence's 3-device limit.
- A good result is cached for 24 hours in `~/.cache/semantic-compiler-mcp/license_state.json` (override the directory with `SC_MCP_LICENSE_STATE_DIR`). Only a hash of the key is stored.
- If the endpoint is unreachable, returns 429 or a 5xx, the last good check is honoured for 7 days (`SC_MCP_LICENSE_GRACE_DAYS`), unless the licence's own expiry has passed. A definitive rejection (invalid, expired, device limit) is refused straight away.
- This is an honour-system check on AGPL-licensed software. It is not copy protection.

## Troubleshooting

- `The MCP server needs the 'mcp' package`: you installed without the extra. Use `[mcp]` as shown above.
- Nothing appears in the client: run `python scripts/mcp_smoke.py -- <your command>` and read its output; server logs go to stderr, stdout carries only protocol messages.
- The first call after install is slower while the template cache is built. Set `SEMANTIC_COMPILER_CACHE_DIR` to put that cache somewhere writable.

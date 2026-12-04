# Install the Semantic Compiler CLI and MCP server

## Terminal CLI

Install the core library with Python 3.10+ and Git:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install 'semantic-compiler-kernel @ git+https://github.com/Shaximus/semantic_compiler_kernel@fca58ba6a4e40090bb786efe59f0039ddf7c7030'
semantic-compiler --text 'PagedAttention uses a block table.'
```

On Windows, activate the environment with `.venv\Scripts\Activate.ps1` in PowerShell. The CLI prints one JSON `summary_v1` result to stdout, including `decision` and `score_provenance`. It also reads piped standard input:

```bash
printf '%s' 'PagedAttention uses a block table.' | semantic-compiler
semantic-compiler --version
```

No MCP SDK or API key is needed for the core CLI. `--mode AUTO` is the default. `--include-raw-input` opts into echoing the complete input; derived fields may contain short excerpts even without that option. Invalid arguments or input over the default 100,000-character limit return a nonzero exit status and a message on stderr. `SC_MCP_MAX_INPUT_CHARS` configures the shared CLI/MCP limit.

## Local MCP server

`semantic-compiler-mcp` runs the Semantic Compiler locally and exposes it to MCP clients over stdio. The compiler performs no network call while compiling. Your MCP host receives the result and may send it to its model provider under that host's settings; a local server does not make the whole client workflow offline.

This is the open-source local server (AGPL-3.0-or-later, see [LICENSE](../LICENSE)). Commercial use is permitted subject to the license; a separate [commercial licence](../COMMERCIAL_LICENSE.md) is available for integrations requiring alternative permissions. No AI Privacy Shield key, hosted Compiler account or repository invitation is required to install it.

## Tools

| Tool | What it does |
|---|---|
| `compile_summary(text, mode="AUTO", include_raw_input=false)` | Compiles `text` and returns the compact `summary_v1` record from `semantic_compiler.api`: decision, scores with provenance, unknowns, contradictions, category errors, next questions. The raw input, normalized input and `forward_text` are omitted unless `include_raw_input` is true. `unknowns`, `next_questions` and `compiler_warnings` can still carry excerpts of up to 200 characters. |
| `assess_system(text, family="AUTO")` | Reads a description of a system and reports which functional components ("organs") it has, lacks or contradicts, from a reference catalog: `agent_service` (sandbox, permission gate, schema validation, injection defence, budget supervisor, audit log, rollback, verifier, secrets isolation, kill switch), `local_inference` (admission control, paged KV blocks, eviction, VRAM budget, sink preservation, prefill/decode isolation, plus speculative-decoding organs when speculation is claimed) and a `generic_service` fallback. Returns `organ_assessment_v1`: per organ `PRESENT`, `ABSENT_CONFIRMED` (the text says it is absent or only planned), `CONFLICTING`, `MISSING` (unobserved) or `NOT_APPLICABLE`, with short excerpts as evidence; medical-ontology pathology risks and treatments for the gaps; and incoherences (an organ that exists although something it depends on does not). Lexical evidence only: it does not inspect code, a silent text is not proof of absence, and `lexical_coverage` is not calibrated. Excerpts of up to 160 characters of the input are returned as evidence. |
| `server_info()` | Kernel version, summary schema, valid modes, input limit. No input text, no secrets. |

Scores are not calibrated (`score_provenance.calibrated` is `false`). Treat the output as a structural reading of the text, not a verdict.

Input is limited to 100,000 characters per call; set `SC_MCP_MAX_INPUT_CHARS` to change it.

## Requirements

Python 3.10 or newer and Git for the source installation below. The server needs the optional `mcp` extra (the MCP Python SDK, 2.x); the core library keeps that dependency optional.

## Install

With [uv](https://docs.astral.sh/uv/) (no manual install, nothing left in your global Python):

```bash
uvx --from 'semantic-compiler-kernel[mcp] @ git+https://github.com/Shaximus/semantic_compiler_kernel@fca58ba6a4e40090bb786efe59f0039ddf7c7030' semantic-compiler-mcp
```

With pip, in a virtual environment:

```bash
python -m venv .venv && source .venv/bin/activate
python -m pip install 'semantic-compiler-kernel[mcp] @ git+https://github.com/Shaximus/semantic_compiler_kernel@fca58ba6a4e40090bb786efe59f0039ddf7c7030'
semantic-compiler-mcp --help
```

The `[mcp]` extra is required for `semantic-compiler-mcp`.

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
        "semantic-compiler-kernel[mcp] @ git+https://github.com/Shaximus/semantic_compiler_kernel@fca58ba6a4e40090bb786efe59f0039ddf7c7030",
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
        "semantic-compiler-kernel[mcp] @ git+https://github.com/Shaximus/semantic_compiler_kernel@fca58ba6a4e40090bb786efe59f0039ddf7c7030",
        "semantic-compiler-mcp"
      ]
    }
  }
}
```

### VS Code

Use **Chat: Open Customizations → MCP Servers → Add Server** and choose a command (stdio). Enter `uvx` with these arguments:

```text
--from "semantic-compiler-kernel[mcp] @ git+https://github.com/Shaximus/semantic_compiler_kernel@fca58ba6a4e40090bb786efe59f0039ddf7c7030" semantic-compiler-mcp
```

For the editor-managed `.vscode/mcp.json` format:

```json
{
  "servers": {
    "semantic-compiler": {
      "type": "stdio",
      "command": "uvx",
      "args": [
        "--from",
        "semantic-compiler-kernel[mcp] @ git+https://github.com/Shaximus/semantic_compiler_kernel@fca58ba6a4e40090bb786efe59f0039ddf7c7030",
        "semantic-compiler-mcp"
      ]
    }
  }
}
```

VS Code also supports Copilot-managed configurations with a different location and format. Use its guided add-server flow or [current configuration reference](https://code.visualstudio.com/docs/agents/reference/mcp-configuration) rather than copying an editor-managed file into a Copilot configuration. The Claude example follows the [MCP local-server guide](https://modelcontextprotocol.io/docs/develop/connect-local-servers).

These are MCP connections to an installed local process. They are not a standalone desktop application, browser extension or native app-store add-on. Automated protocol and installed-wheel checks cover the server; the graphical clients are configuration examples, not a claim of manual GUI testing.

### Any other MCP client (stdio)

Command: `uvx`
Arguments: `--from "semantic-compiler-kernel[mcp] @ git+https://github.com/Shaximus/semantic_compiler_kernel@fca58ba6a4e40090bb786efe59f0039ddf7c7030" semantic-compiler-mcp`

If you installed with pip into a virtual environment, use the absolute path to that environment's `semantic-compiler-mcp` as the command and no arguments.

### Streamable HTTP (optional)

```bash
semantic-compiler-mcp --transport streamable-http --port 8000
```

This listens on `127.0.0.1` only, with no authentication. Binding another address prints a warning: put your own authenticating proxy in front of it. If you run a modified version as a network service for other people, AGPL-3.0 section 13 requires you to offer them the source.

## Troubleshooting

- `The MCP server needs the 'mcp' package`: you installed without the extra. Use `[mcp]` as shown above.
- Nothing appears in the client: run `python scripts/mcp_smoke.py -- <your command>` and read its output; server logs go to stderr, stdout carries only protocol messages.
- The first call after install is slower while the template cache is built. Set `SEMANTIC_COMPILER_CACHE_DIR` to put that cache somewhere writable.

# mcp_server

**Status: Planned for after v0.1.** No code yet. Implements the MCP part of [skill-and-mcp.md](../../../docs/specs/skill-and-mcp.md#mcp-server-after-v01).

## What goes here

- A stdio MCP server, installed only with the `peekpx[mcp]` extra.
- One tool per command, `peekpx_<command>`, with `inputSchema` built from the CLI options and `outputSchema` from [schemas/](../schemas/README.md).
- Allowed-directory checks for every path.
- `resource_link` results for written files; inline images only on request and within budget.

## Rules

- Calls `commands` directly, the same functions the CLI calls; no subprocess. This settles the open point in [ADR 0004](../../../docs/adr/0004-cli-first-with-thin-skill-and-mcp-layers.md) once that ADR is accepted.
- Imports the `mcp` SDK only inside this folder, so the base install never needs it.
- No network listener and no tool that the CLI does not have ([SECURITY.md](../../../SECURITY.md#the-mcp-server)).
- The folder is named `mcp_server` so it never shadows the `mcp` SDK.

## Naming rules

Modules: `server`, `tools`, `paths`.

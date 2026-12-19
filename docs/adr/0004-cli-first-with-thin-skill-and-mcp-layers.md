# 0004. CLI first, with the skill and MCP server as thin layers

- Status: Accepted (2026-12-19)
- Date: 2026-12-18

## Context

[PLAN.md](../../PLAN.md) lists three surfaces: a command-line tool, an agent skill file with plugin folders, and an optional MCP server. Comparable projects ship `SKILL.md` plus a scripts folder, and some add an MCP server. With about 40 hours for the first version, there is time to build and test the image logic once, not three times.

## Decision

The CLI is the only implementation of each operation, on top of a core library. `SKILL.md` and the plugin folders describe how to call the CLI and read its JSON. The MCP server, when it exists, maps each tool to one core operation and returns the same JSON as the CLI. Neither layer adds operations the CLI lacks.

## Consequences

- One set of tests covers the behaviour; the layers need only sync tests ([INTEGRATIONS.md](../INTEGRATIONS.md#keeping-them-in-sync)).
- Any agent that can run a shell command can use the tool, with or without plugin or MCP support.
- MCP-specific features, such as returning image content inline, are limited to what the CLI can also express.

## Alternatives considered

- MCP server as the main interface: excludes agents without MCP support and adds a long-running process to secure.
- Separate scripts per skill, as some comparable skills do: faster to start, but output formats drift between scripts.

## Open before acceptance

Whether the MCP server should call the core library directly or run the CLI as a subprocess.

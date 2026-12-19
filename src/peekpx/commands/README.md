# commands

**Status: Planned.** No code yet.

## What goes here

One module per command in the [v0.1 specs](../../../docs/specs/README.md#commands): `inspect`, `zoom`, `tile`, `grid`, `diff`, `contact_sheet`, `annotate`, `blur`, `convert`, `doctor`.

Each module:

- takes already-parsed options as typed values;
- validates them against its spec;
- calls `core`, `diff`, `tiling` or `render`;
- returns the `result` object and any warnings, or raises a documented error.

The CLI and the MCP server both call these modules, so they return the same JSON ([ADR 0004](../../../docs/adr/0004-cli-first-with-thin-skill-and-mcp-layers.md)).

## Naming rules

- Module name = command name with hyphens as underscores.
- Result field names match the spec tables exactly; a renamed field is a breaking change ([CLI-CONTRACT.md](../../../docs/CLI-CONTRACT.md#what-counts-as-a-breaking-change)).
- No module writes to standard output or standard error.

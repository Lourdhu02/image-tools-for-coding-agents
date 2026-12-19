# peekpx package

**Status: Planned.** No code yet. Implements the [v0.1 specs](../../docs/specs/README.md).

## Subpackages

| Folder | Responsibility | Implements |
|---|---|---|
| [core/](core/README.md) | Loading with limits, orientation, regions, the result envelope, errors, safe output paths | [json-output.md](../../docs/specs/json-output.md), [SECURITY.md](../../SECURITY.md#threat-model) |
| [commands/](commands/README.md) | One module per command: validates options, calls core, diff, tiling and render, returns the `result` object | [commands/](../../docs/specs/README.md#commands) |
| [diff/](diff/README.md) | Pixel difference, cell grouping, region extraction | [diff.md](../../docs/specs/commands/diff.md), [ADR 0006](../../docs/adr/0006-diff-method.md) |
| [tiling/](tiling/README.md) | Tile and grid layout maths, fit profiles | [tile.md](../../docs/specs/commands/tile.md), [fit-profiles.md](../../docs/specs/fit-profiles.md) |
| [render/](render/README.md) | Drawing: grid lines and labels, boxes, contact sheets, blur, fonts | [grid.md](../../docs/specs/commands/grid.md), [annotate.md](../../docs/specs/commands/annotate.md), [contact-sheet.md](../../docs/specs/commands/contact-sheet.md), [blur.md](../../docs/specs/commands/blur.md) |
| [cli/](cli/README.md) | Argument parsing, printing JSON, exit codes | [CLI-CONTRACT.md](../../docs/CLI-CONTRACT.md) |
| [mcp_server/](mcp_server/README.md) | Optional MCP server, after v0.1 | [skill-and-mcp.md](../../docs/specs/skill-and-mcp.md#mcp-server-after-v01) |
| [schemas/](schemas/README.md) | JSON Schema files, one per command | [json-output.md](../../docs/specs/json-output.md#schema-files) |

## Dependency direction

`cli` and `mcp_server` call `commands`. `commands` calls `core`, `diff`, `tiling` and `render`. Those four never import `commands`, `cli` or `mcp_server`. Only `core` opens image files.

## Naming rules

- Module and folder names: lowercase, underscores, no abbreviations a newcomer would need explained.
- `mcp_server`, not `mcp`, so it is never confused with the `mcp` SDK package.
- Command modules are named after the command with hyphens as underscores: `contact_sheet`.
- Public functions return plain data (dicts, lists, dataclasses); only `cli` prints.

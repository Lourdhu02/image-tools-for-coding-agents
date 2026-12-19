# tiling

**Status: Planned.** No code yet. Implements the layout parts of [tile.md](../../../docs/specs/commands/tile.md), [grid.md](../../../docs/specs/commands/grid.md) and [contact-sheet.md](../../../docs/specs/commands/contact-sheet.md), and the [fit profiles](../../../docs/specs/fit-profiles.md).

## What goes here

- Tile layout: rows, columns, overlap and the source region of each tile.
- Grid layout: automatic step and line positions.
- Contact sheet layout: columns, cell regions and scale per input.
- Fit profiles: the profile table with its checked-on date, the resize rule and token estimates.

## Rules

- Layout only: integers in, integers out. No pixels, no files.
- The fit-profile table is data with a source URL per row, matching [technical-agent-image-limits.md](../../../docs/research/technical-agent-image-limits.md).
- The Anthropic resize estimate must reproduce the documented example, 1920 x 1080 to 1456 x 819.

## Naming rules

Modules: `tiles`, `grid_layout`, `sheet_layout`, `fit_profiles`.

# Architecture

**Status: Proposed.** Nothing here is built yet. Decisions that are settled or proposed link to their ADR. Updated after the [research of 18 December 2026](research/README.md).

## Goal

Let a coding agent look at an image at native resolution and get back facts it can act on: sizes, coordinates, changed regions, and what its own host will do to the image. PLAN.md describes it as a local command-line tool, an agent skill file and an optional MCP server.

## Components

```text
            agent
     ┌────────┴─────────┐
 skill file         MCP server (optional, after v0.1)
 (SKILL.md +        stdio, same operations
  plugin manifests)      │
     │                   │
    CLI ─────────────────┤
     │                   │
     └──── commands ─────┘
              │
   core · diff · tiling · render
              │
        Pillow (ADR 0007, proposed)
```

### Core library

Pure functions that take decoded images and parameters and return plain data plus any output images. It is split into `core`, `diff`, `tiling` and `render` (see the [module map](#folder-and-module-map)). It owns:

- loading with a format allowlist, pixel limits per frame and EXIF orientation ([SECURITY.md](../SECURITY.md#decoding-untrusted-images));
- the coordinate model: origin at the top-left, x to the right, y down, integer pixels of the oriented image;
- the [fit profiles](specs/fit-profiles.md) that say what each model tier will do to an image;
- each operation: inspect, crop, tile, grid, diff, contact sheet, annotate, blur, convert.

It does not print, parse arguments or know about agents.

### Commands

One module per command. Each validates options against its [spec](specs/README.md#commands), calls the core and returns the `result` object. The CLI and the MCP server both call these modules, so both return the same JSON.

### CLI

A thin layer over the commands. It parses arguments, calls one command, prints one JSON document to standard output and exits with a documented code. Human-readable messages go to standard error. The contract is in [CLI-CONTRACT.md](CLI-CONTRACT.md); JSON output is the public interface ([ADR 0003](adr/0003-json-output-is-the-public-contract.md)).

### Skill file and plugin manifests

`SKILL.md` tells an agent when to reach for each command and how to read the JSON. It follows the open Agent Skills format, and one plugin folder carries manifests for Claude Code and Codex ([skill-and-mcp.md](specs/skill-and-mcp.md)). They contain no image logic. See [INTEGRATIONS.md](INTEGRATIONS.md).

### MCP server (optional)

A later addition for hosts that prefer MCP tools to shell commands. Each tool maps to one command module and returns the same JSON as structured content, with links to written files. It runs over stdio only. See [INTEGRATIONS.md](INTEGRATIONS.md#mcp-server).

## Folder and module map

| Folder | Module role | Spec it implements | ADR |
|---|---|---|---|
| [src/peekpx/core/](../src/peekpx/core/README.md) | Loading, limits, orientation, regions, envelope, errors, safe output paths | [json-output.md](specs/json-output.md) | [0003](adr/0003-json-output-is-the-public-contract.md), [0007](adr/0007-dependency-policy.md) |
| [src/peekpx/commands/](../src/peekpx/commands/README.md) | One module per command | [specs/commands/](specs/README.md#commands) | [0004](adr/0004-cli-first-with-thin-skill-and-mcp-layers.md) |
| [src/peekpx/diff/](../src/peekpx/diff/README.md) | Difference mask, cells, regions | [diff.md](specs/commands/diff.md) | [0006](adr/0006-diff-method.md) |
| [src/peekpx/tiling/](../src/peekpx/tiling/README.md) | Tile, grid and sheet layout; fit profiles | [tile.md](specs/commands/tile.md), [fit-profiles.md](specs/fit-profiles.md) | - |
| [src/peekpx/render/](../src/peekpx/render/README.md) | Grid overlay, marks, contact sheet, hiding regions, diff image, fonts | [grid.md](specs/commands/grid.md), [annotate.md](specs/commands/annotate.md), [blur.md](specs/commands/blur.md) | - |
| [src/peekpx/cli/](../src/peekpx/cli/README.md) | Entry point, options, JSON printing, exit codes | [CLI-CONTRACT.md](CLI-CONTRACT.md) | [0003](adr/0003-json-output-is-the-public-contract.md) |
| [src/peekpx/mcp_server/](../src/peekpx/mcp_server/README.md) | Optional MCP server | [skill-and-mcp.md](specs/skill-and-mcp.md) | [0004](adr/0004-cli-first-with-thin-skill-and-mcp-layers.md) |
| [src/peekpx/schemas/](../src/peekpx/schemas/README.md) | JSON Schema per command | [json-output.md](specs/json-output.md#schema-files) | [0003](adr/0003-json-output-is-the-public-contract.md) |
| [skill/](../skill/README.md) | Skill folder and plugin manifests | [skill-and-mcp.md](specs/skill-and-mcp.md) | [0004](adr/0004-cli-first-with-thin-skill-and-mcp-layers.md), [0009](adr/0009-package-and-command-name.md) |
| [tests/](../tests/README.md) | Unit, golden, snapshot, integration and hostile tests; fixtures | [TESTING.md](TESTING.md) | - |
| [examples/](../examples/README.md) | Worked examples for the README cases | [functional-spec.md](specs/functional-spec.md) | - |
| [scripts/](../scripts/README.md) | Fixture generation, skill reference generation, benchmarks | - | - |

Imports flow one way: `cli` and `mcp_server` call `commands`; `commands` calls `core`, `diff`, `tiling` and `render`; those never import upwards. Only `core` opens image files.

## Principles

- **Local only.** No network calls, accounts or API keys ([ADR 0002](adr/0002-local-only-processing.md)).
- **CLI first.** The skill and the MCP server are thin layers over the same commands, so there is one implementation to test ([ADR 0004](adr/0004-cli-first-with-thin-skill-and-mcp-layers.md)).
- **One dependency.** Pillow only at runtime ([ADR 0007](adr/0007-dependency-policy.md), proposed).
- **Explicit units.** Every coordinate and size in JSON is in pixels of a named image, and every region says which image it refers to.
- **Fit the host.** Outputs meant for the agent's eyes are sized so the host will not shrink them again, and the JSON says whether they fit ([fit profiles](specs/fit-profiles.md)).
- **No surprises on disk.** Commands write only where told to and do not overwrite by default.

## Settled by research, pending acceptance

- **Dependencies:** Pillow 13.0 or later and nothing else ([ADR 0007](adr/0007-dependency-policy.md)).
- **Diff method:** threshold, cells, union-find ([ADR 0006](adr/0006-diff-method.md)).
- **Builds:** one wheel on PyPI, no standalone executables for v0.1 ([ADR 0008](adr/0008-distribution-pypi-only.md)).
- **Name:** `peekpx` ([ADR 0009](adr/0009-package-and-command-name.md)).
- **EXIF orientation:** coordinates refer to the oriented image by default; `--no-orient` switches to stored pixels ([json-output.md](specs/json-output.md#shared-options)).
- **MCP server:** calls the command modules directly, not the CLI as a subprocess ([mcp_server](../src/peekpx/mcp_server/README.md)).

## Open questions

- **Large images.** v0.1 decodes whole images, so a 900-megapixel RGB image needs about 3.6 GB [I]. Streaming tiles from tiled TIFF or reduced-scale JPEG, or an optional pyvips extra, is after v0.1 ([technical-image-safety.md](research/technical-image-safety.md#large-image-behaviour)).
- **Diff speed.** Pure Python grouping must be benchmarked on large pairs; numpy is the fallback ([ADR 0006](adr/0006-diff-method.md)).
- **Memory budget.** How to choose and detect it without extra dependencies.

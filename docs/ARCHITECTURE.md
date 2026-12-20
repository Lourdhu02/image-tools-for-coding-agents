# Architecture

**Status: Implemented, not released.** The unreleased 0.1.0 code follows this document, except the MCP server, which is after v0.1. Decisions link to their ADR. Updated after the [research of 18 December 2026](research/README.md) and the first implementation on 20 December 2026.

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
        Pillow (ADR 0007)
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
| `src/peekpx/core/` | `loading` (format list, pixel limits, orientation), `regions`, `envelope`, `errors` (error and warning codes), `outputs` (safe paths, atomic writes), `metadata`, `memory` | [json-output.md](specs/json-output.md) | [0003](adr/0003-json-output-is-the-public-contract.md), [0007](adr/0007-dependency-policy.md) |
| `src/peekpx/commands/` | One module per command, each with an options dataclass and a `run` function | [specs/commands/](specs/README.md#commands) | [0004](adr/0004-cli-first-with-thin-skill-and-mcp-layers.md) |
| `src/peekpx/diff/` | `mask` (threshold, ignored areas), `cells` (cell grid, union-find), `regions` (exact boxes, counts, selection) | [diff.md](specs/commands/diff.md) | [0006](adr/0006-diff-method.md) |
| `src/peekpx/tiling/` | `tiles`, `grid_layout`, `sheet_layout`, `fit_profiles` | [tile.md](specs/commands/tile.md), [fit-profiles.md](specs/fit-profiles.md) | - |
| `src/peekpx/render/` | `grid_overlay`, `marks`, `contact_sheet`, `redact`, `diff_image`, `fonts`, `colours` | [grid.md](specs/commands/grid.md), [annotate.md](specs/commands/annotate.md), [blur.md](specs/commands/blur.md) | - |
| `src/peekpx/cli/` | `main` (entry point, exit codes), `options` (argument parsing), `output` (JSON printing) | [CLI-CONTRACT.md](CLI-CONTRACT.md) | [0003](adr/0003-json-output-is-the-public-contract.md) |
| [src/peekpx/mcp_server/](../src/peekpx/mcp_server/README.md) | Optional MCP server | [skill-and-mcp.md](specs/skill-and-mcp.md) | [0004](adr/0004-cli-first-with-thin-skill-and-mcp-layers.md) |
| `src/peekpx/schemas/` | `common.schema.json` and one `<command>.schema.json` per command, with a loader | [json-output.md](specs/json-output.md#schema-files) | [0003](adr/0003-json-output-is-the-public-contract.md) |
| [skill/](../skill/skills/peekpx/SKILL.md) | `skills/peekpx/SKILL.md`, its `references/`, `plugin.json` and `.claude-plugin/plugin.json` | [skill-and-mcp.md](specs/skill-and-mcp.md) | [0004](adr/0004-cli-first-with-thin-skill-and-mcp-layers.md), [0009](adr/0009-package-and-command-name.md) |
| `tests/` | `unit/`, `golden/`, `snapshots/`, `integration/`, `hostile/`; images are generated in each test | [TESTING.md](TESTING.md) | - |
| [examples/](../examples/README.md) | Worked examples for the README cases | [functional-spec.md](specs/functional-spec.md) | - |
| [scripts/](../scripts/README.md) | Fixture generation, skill reference generation, benchmarks | - | - |

Imports flow one way: `cli` and `mcp_server` call `commands`; `commands` calls `core`, `diff`, `tiling` and `render`; those never import upwards. Only `core` opens image files, and only `cli` prints.

## Principles

- **Local only.** No network calls, accounts or API keys ([ADR 0002](adr/0002-local-only-processing.md)).
- **CLI first.** The skill and the MCP server are thin layers over the same commands, so there is one implementation to test ([ADR 0004](adr/0004-cli-first-with-thin-skill-and-mcp-layers.md)).
- **One dependency.** Pillow only at runtime ([ADR 0007](adr/0007-dependency-policy.md)).
- **Explicit units.** Every coordinate and size in JSON is in pixels of a named image, and every region says which image it refers to.
- **Fit the host.** Outputs meant for the agent's eyes are sized so the host will not shrink them again, and the JSON says whether they fit ([fit profiles](specs/fit-profiles.md)).
- **No surprises on disk.** Commands write only where told to and do not overwrite by default.

## Settled decisions

- **Dependencies:** Pillow 13.0 or later and nothing else ([ADR 0007](adr/0007-dependency-policy.md)).
- **Diff method:** threshold, cells, union-find ([ADR 0006](adr/0006-diff-method.md)).
- **Builds:** one wheel on PyPI, no standalone executables for v0.1 ([ADR 0008](adr/0008-distribution-pypi-only.md)).
- **Name:** `peekpx` ([ADR 0009](adr/0009-package-and-command-name.md)).
- **EXIF orientation:** coordinates refer to the oriented image by default; `--no-orient` switches to stored pixels ([json-output.md](specs/json-output.md#shared-options)).
- **MCP server:** calls the command modules directly, not the CLI as a subprocess ([mcp_server](../src/peekpx/mcp_server/README.md)).

## Decisions made in the 0.1.0 code

- **Loading.** The file is opened with Pillow's own size check turned off, then every frame's size is checked against `--max-pixels` before any pixel is decoded. A file Pillow cannot identify is `decode_failed` if it starts with the signature of an accepted format, and `unsupported_format` otherwise.
- **Memory budget.** Half of the physical memory, read with `os.sysconf` or `GlobalMemoryStatusEx`, or 4 GiB when it cannot be read. Each command estimates 4 bytes per pixel for every copy it needs and fails with `memory_limit_exceeded` before decoding.
- **`inspect` never decodes pixels.** For PNG it reads EXIF only from an `eXIf` chunk before the image data.
- **Writing.** Outputs are written to a temporary file in the target directory and moved into place, so a failed run leaves no partial file. Metadata is removed unless `convert --keep-metadata` is given.
- **Fonts.** Labels use the font built into Pillow, so no font file is shipped and labels look the same on every platform.
- **`diff`.** Exit code 0 unless `--exit-code` is given. Ignore areas past the image edge are clipped, not refused. `--cell` is limited to 256 so a single changed pixel always survives the two reduction passes.
- **Index bases.** Tile `index`, `row` and `column` start at 0, like file names. Diff region `id` and contact sheet `index` start at 1, matching the numbers drawn on the images.

## Open questions

- **Large images.** v0.1 decodes whole images, so a 900-megapixel RGB image needs about 3.6 GB [I]. Streaming tiles from tiled TIFF or reduced-scale JPEG, or an optional pyvips extra, is after v0.1 ([technical-image-safety.md](research/technical-image-safety.md#large-image-behaviour)).
- **Diff speed.** On one Windows laptop, a 3840 x 2160 pair with every cell changed took about 2.5 seconds including the diff image, and a pair with 300 small changes under one second. The benchmark on all three systems and on a 100-megapixel pair is still to do; numpy is the fallback ([ADR 0006](adr/0006-diff-method.md)).
- **Memory budget.** Whether half of physical memory is the right default, and whether to expose it as an option.

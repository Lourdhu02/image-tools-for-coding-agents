# CLI contract

**Status: Implemented, not released.** The unreleased 0.1.0 code follows this contract. It can still change before v0.1.0 ships. Comments are welcome in an issue or in the Ideas discussion category.

The command name is `peekpx` ([ADR 0009](adr/0009-package-and-command-name.md)). Once v0.1.0 ships, this document describes a public interface and changes follow [What counts as a breaking change](#what-counts-as-a-breaking-change).

This page holds the rules every command shares. Per-command options, result fields and errors are in the [v0.1 specs](specs/README.md), checked against the [research of 18 December 2026](research/README.md).

## Commands

From the first version checklist in [PLAN.md](../PLAN.md):

| Command | Purpose | Writes files |
|---|---|---|
| `inspect IMAGE` | Size, format, colour mode, metadata, and what each model tier will resize it to. | No |
| `zoom IMAGE --region X,Y,W,H` | Crop a region at native resolution, optionally scaled up for viewing. | Yes |
| `tile IMAGE` | Split a large image into tiles of a given size, with optional overlap. Lists each tile's region in the source. | Yes |
| `grid IMAGE` | Overlay a labelled coordinate grid so the agent can name a location. | Yes |
| `diff BEFORE AFTER` | Compare two images and return the changed regions. | Optional |
| `contact-sheet IMAGE...` | Lay several images out on one sheet with labels. | Yes |
| `annotate IMAGE` | Draw boxes, points or labels on regions. | Yes |
| `blur IMAGE --region X,Y,W,H` | Blur a region, for example to hide private data before sharing. | Yes |
| `convert IMAGE --out PATH` | Convert to PNG, WebP or JPEG, with the format taken from the extension, and optionally shrink. | Yes |
| `doctor` | Report versions, supported formats and limits. | No |

Planned after v0.1, only if the project continues: `measure`, distances between points, which PLAN.md describes but does not put on the first version checklist.

Options, flag names and defaults per command are drafted in [specs/commands/](specs/README.md#commands). Shared options (`--force`, `--max-pixels`, `--no-orient`) are in [json-output.md](specs/json-output.md#shared-options).

## Output streams

- Standard output carries exactly one JSON document per run, success or failure.
- Standard error carries human-readable progress and warnings. Agents should not parse it.
- Files are written only to paths the user gives. Existing files are not overwritten unless `--force` is passed.

## JSON output rules

Every document has these top-level fields:

| Field | Type | Meaning |
|---|---|---|
| `schema_version` | string | Version of the output schema, for example `"1"`. Changes only on a breaking change to the output. |
| `tool_version` | string | Package version that produced the output. |
| `command` | string | The command that ran, for example `"diff"`. |
| `ok` | boolean | `true` on success. |
| `result` | object | Command-specific data. Present when `ok` is `true`. |
| `error` | object | `code` (stable string) and `message` (human text). Present when `ok` is `false`. |
| `warnings` | array | May be empty. Objects with a stable `code` and a `message` ([json-output.md](specs/json-output.md#warning-object)). |

Further rules:

- Field names are `snake_case` English words. No abbreviations that need a glossary.
- Every size and coordinate is in integer pixels, and every region states which image it refers to.
- Paths in output are as the user gave them, or absolute if the tool created the file.
- Field order is stable, so output can be diffed, but parsers must not rely on it.
- Each command's `result` shape is documented with a JSON Schema file (JSON Schema 2020-12) shipped in the package under `peekpx/schemas/` and checked by the snapshot tests. The shapes are described in the [command specs](specs/README.md#commands).
- Stable `error.code` values and their exit codes are listed in [json-output.md](specs/json-output.md#error-codes).

Example of the shape for `diff`:

```json
{
  "schema_version": "1",
  "tool_version": "0.1.0",
  "command": "diff",
  "ok": true,
  "result": {
    "before": {"path": "before.png", "width": 1440, "height": 900},
    "after": {"path": "after.png", "width": 1440, "height": 900},
    "regions": [
      {"id": 1, "region": {"x": 1200, "y": 340, "width": 200, "height": 80}, "changed_pixels": 1312}
    ]
  },
  "warnings": []
}
```

The numbers are illustrative, not measured. The full draft `result` for `diff` is in [specs/commands/diff.md](specs/commands/diff.md).

## What counts as a breaking change

Breaking, needs a new `schema_version`, a `!` commit and a migration note:

- removing or renaming a field;
- changing a field's type, unit or meaning;
- changing the coordinate conventions below;
- changing an exit code's meaning or an `error.code` value;
- removing a command or option, or changing a default so the same command gives different results.

Not breaking, still listed in the changelog:

- adding a field, command, option or `error.code`;
- adding text to `warnings`;
- changing `error.message` or anything on standard error.

Agents and scripts should ignore fields they do not know.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Success. For `diff`, the images were compared, whether or not they differ. |
| 1 | `diff` only, with `--exit-code`: the images differ. |
| 2 | Usage error: unknown option, bad region, missing argument. |
| 3 | Input error: file missing, unreadable, unsupported or malformed. |
| 4 | Limit error: image over the pixel limit or another safety limit. |
| 5 | Output error: target exists without `--force`, or cannot be written. |
| 70 | Internal error. Please report it as a bug. |

`diff` exits with 0 when the images were compared, whether or not they differ. It exits with 1 for differences only when `--exit-code` is given, as `git diff --exit-code` does.

## Coordinate conventions

- Origin is the top-left pixel. `x` increases to the right, `y` increases downwards.
- Units are whole pixels of the decoded source image at native resolution, never of a scaled preview.
- A region is `x, y, width, height`. In JSON it is an object with those four fields. It covers columns `x` to `x + width - 1` and rows `y` to `y + height - 1`.
- A region that extends past the image edge is an error, not silently clipped, unless `--clip` is passed.
- EXIF orientation: proposed after research, coordinates refer to the orientation-corrected image by default, as Pillow's `ImageOps.exif_transpose` produces it [V] (https://pillow.readthedocs.io/en/stable/reference/ImageOps.html). `--no-orient` switches to stored pixels. `inspect` reports both sizes, and every image reference states `orientation_applied`.
- `grid` labels use the same coordinates, so a location read from a grid can be passed straight to `zoom`.
- Model hosts resize images before the model sees them, by rules that differ per vendor and tier [V] ([research](research/technical-agent-image-limits.md)). Coordinates in JSON are always in source pixels, never in the host's resized copy. The [fit profiles](specs/fit-profiles.md) report the host's resized size separately.

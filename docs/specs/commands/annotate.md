# `annotate`

**Status: Draft**, 18 December 2026. Shared objects, options and error codes are in [json-output.md](../json-output.md).

## Purpose

Draw boxes, points and short labels on a copy of an image, so an agent can show a developer what it means.

## Synopsis

Planned: `peekpx annotate IMAGE --box 1200,340,200,80:"Save button" --out marked.png`

## Inputs

One image path, and at least one mark from options or from a regions file.

## Options

| Option | Default | Meaning |
|---|---|---|
| `--out PATH` | required | Output file, `.png` or `.webp`. |
| `--box X,Y,W,H[:LABEL]` | none | Rectangle with an optional label. Repeatable. |
| `--point X,Y[:LABEL]` | none | Marker with an optional label. Repeatable. |
| `--regions-from FILE` | none | Read boxes from a saved `diff` result; each region is drawn with its `id`. |
| `--colour` | `auto` | Named colour or `#rrggbb`. Auto picks a colour that contrasts with the image. |
| `--line-width N` | 3 | Pixels. |
| Shared options | | `--force`, `--max-pixels`, `--no-orient`. |

## Result fields

| Field | Type | Meaning |
|---|---|---|
| `source` | image reference | |
| `marks` | array | One per mark drawn: `kind` (`box` or `point`), `region` or `x` and `y`, `label` (string or null). |
| `output` | output file | |

## Errors

`usage_error` (no marks), `invalid_region`, `region_out_of_bounds`, `file_not_found`, `unsupported_format`, `decode_failed`, `pixel_limit_exceeded`, `output_exists`, `output_not_writable`. A `--regions-from` file that is not a valid `diff` result is a `usage_error`.

## Limits

- Labels up to 80 characters, drawn with the bundled font.
- At most 500 marks.

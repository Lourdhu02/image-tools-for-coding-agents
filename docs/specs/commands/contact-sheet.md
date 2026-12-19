# `contact-sheet`

**Status: Draft**, 18 December 2026. Shared objects, options and error codes are in [json-output.md](../json-output.md).

## Purpose

Lay several images out on one labelled sheet, so an agent can compare them in one look and then open the one it needs.

## Synopsis

Planned: `peekpx contact-sheet a.png b.png c.png --out sheet.png`

## Inputs

Two or more image paths.

## Options

| Option | Default | Meaning |
|---|---|---|
| `--out PATH` | required | Output file, `.png` or `.webp`. |
| `--columns N` | auto | Auto picks the most square layout. |
| `--cell N` | 512 | Longest side of each cell in pixels. Images are shrunk to fit, never enlarged. |
| `--labels` | `index` | `index` (1, 2, 3), `name` (file name, cut to 40 characters) or `none`. |
| `--fit PROFILE` | `none` | Warn with `exceeds_fit` if the sheet will be resized by that profile. |
| `--max-images N` | 100 | Refuse more inputs than this. |
| Shared options | | `--force`, `--max-pixels`, `--no-orient`. |

## Result fields

| Field | Type | Meaning |
|---|---|---|
| `output` | output file | |
| `columns`, `rows` | integer | |
| `cells` | array | One per input: `index`, `source` (image reference), `cell_region` (where it sits on the sheet), `scale` (sheet pixels per source pixel). |
| `fit` | fit check | Only with `--fit`. |

## Errors

`usage_error` (fewer than two inputs), `file_not_found`, `unsupported_format`, `decode_failed`, `pixel_limit_exceeded`, `too_many_outputs`, `output_exists`, `output_not_writable`, `format_dimension_limit`.

## Limits

- Inputs are decoded one at a time and shrunk before the next is opened, to bound memory [I].
- Labels from file names are drawn as text only; they never become paths.

## Open questions

- Accepting a directory or glob as input. For now the shell expands globs.

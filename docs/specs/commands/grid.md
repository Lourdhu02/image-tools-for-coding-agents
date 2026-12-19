# `grid`

**Status: Draft**, 18 December 2026. Shared objects, options and error codes are in [json-output.md](../json-output.md).

## Purpose

Write a copy of the image with a labelled coordinate grid, so the agent can name a location in source pixels and pass it to `zoom`.

Research shows grids help some models and hurt others [V] (https://arxiv.org/abs/2411.18270) [S] (https://arxiv.org/pdf/2502.12084). The grid is therefore always a separate output, never drawn on an image the agent uses for reading detail [I].

## Synopsis

Planned: `peekpx grid IMAGE --out grid.png`

## Inputs

One image path.

## Options

| Option | Default | Meaning |
|---|---|---|
| `--out PATH` | required | Output file, `.png` or `.webp`. |
| `--step N` | auto | Grid spacing in source pixels. Auto picks 50, 100, 200, 250, 500 or 1,000 so the longest side has 8 to 20 lines. |
| `--region X,Y,W,H` | whole image | Draw the grid on a crop, still labelled in source coordinates. |
| `--labels` | `edges` | `edges` labels lines on all four borders; `none` draws lines only. |
| `--colour` | `auto` | `auto` picks black or white lines with a contrasting outline. |
| Shared options | | `--force`, `--max-pixels`, `--no-orient`. |

## Result fields

| Field | Type | Meaning |
|---|---|---|
| `source` | image reference | |
| `region` | region | Area drawn. |
| `step` | integer | |
| `x_lines`, `y_lines` | array of integers | Source coordinates of each line. |
| `output` | output file | |

## Errors

`invalid_region`, `region_out_of_bounds`, `file_not_found`, `unsupported_format`, `decode_failed`, `pixel_limit_exceeded`, `output_exists`, `output_not_writable`.

## Limits

- Labels use a font shipped with the package or built into Pillow, so golden images match on every platform ([PLATFORMS.md](../../PLATFORMS.md#platform-specific-risks-to-test)).
- Label size scales with the output so labels stay readable after the host resizes it [I].

## Open questions

- Cell labels (A1, B2) as well as pixel labels. Pixel labels are simpler to pass to `zoom`.

# `zoom`

**Status: Draft**, 18 December 2026. Shared objects, options and error codes are in [json-output.md](../json-output.md).

## Purpose

Crop a region at native resolution and write it as a lossless image, optionally enlarged with nearest-neighbour scaling, so the agent can read small detail. This is the step the vendors themselves recommend for small detail [V] (https://platform.claude.com/docs/en/build-with-claude/vision).

## Synopsis

Planned: `peekpx zoom IMAGE --region X,Y,W,H --out crop.png`

## Inputs

One image path and one region.

## Options

| Option | Default | Meaning |
|---|---|---|
| `--region X,Y,W,H` | required | Region in source pixels. |
| `--out PATH` | required | Output file. Format from the extension: `.png` or `.webp` (lossless). |
| `--scale N` | 1 | Integer enlargement, 1 to 8, nearest-neighbour, so pixel edges stay sharp. |
| `--clip` | off | Clip a region that extends past the edge instead of failing. |
| `--fit PROFILE` | `none` | Add a fit check and warn with `exceeds_fit` if the output will be resized by that profile. The crop is never shrunk. |
| `--grid STEP` | off | Draw a grid on the crop labelled in source coordinates, every STEP source pixels. |
| Shared options | | `--force`, `--max-pixels`, `--no-orient`. |

## Result fields

| Field | Type | Meaning |
|---|---|---|
| `source` | image reference | |
| `region` | region | The region cropped, after clipping. |
| `clipped` | boolean | `true` if `--clip` changed the region. |
| `scale` | integer | |
| `output` | output file | |
| `fit` | fit check | Only with `--fit`. |

To map a point in the output back to the source: `source_x = region.x + floor(output_x / scale)`, same for y [I].

## Errors

`invalid_region`, `region_out_of_bounds`, `file_not_found`, `unsupported_format`, `decode_failed`, `pixel_limit_exceeded`, `output_exists`, `output_not_writable`, `format_dimension_limit`.

## Limits

- Output is lossless so text edges are not blurred by compression [V] (https://platform.claude.com/docs/en/build-with-claude/vision).
- Output metadata is stripped.
- The whole source is decoded, because Pillow's crop is not lazy [V] (https://pillow.readthedocs.io/en/stable/reference/Image.html).

## Open questions

- Several regions in one call, writing one file each.
- Whether `--out` should default to a generated name next to the input. Current rule: no writing without a path.

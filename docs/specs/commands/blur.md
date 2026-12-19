# `blur`

**Status: Draft**, 18 December 2026. Shared objects, options and error codes are in [json-output.md](../json-output.md).

## Purpose

Hide parts of an image, such as tokens, email addresses or faces, before it is shared.

## Synopsis

Planned: `peekpx blur IMAGE --region 40,600,300,24 --method fill --out safe.png`

## Inputs

One image path and at least one region.

## Options

| Option | Default | Meaning |
|---|---|---|
| `--region X,Y,W,H` | required | Area to hide. Repeatable. |
| `--out PATH` | required | Output file. |
| `--method` | `fill` | `fill` (solid box), `pixelate` or `gaussian`. |
| `--strength N` | 16 | Block size for `pixelate`, radius for `gaussian`. |
| `--clip` | off | Clip regions at the edge instead of failing. |
| Shared options | | `--force`, `--max-pixels`, `--no-orient`. |

The default is `fill` because blurred or pixelated text can sometimes be recovered, while a solid box removes the pixels [I]. The docs and the skill say so.

## Result fields

| Field | Type | Meaning |
|---|---|---|
| `source` | image reference | |
| `regions` | array of regions | Areas hidden, after clipping. |
| `method` | string | |
| `output` | output file | |
| `metadata_stripped` | boolean | Always `true`; metadata can hold private data too. |

## Errors

`invalid_region`, `region_out_of_bounds`, `file_not_found`, `unsupported_format`, `decode_failed`, `pixel_limit_exceeded`, `output_exists`, `output_not_writable`.

## Limits

- Writing over the input file needs `--force`, like any other existing target.
- The tool hides only the regions it is given; it does not find private data.

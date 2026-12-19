# `tile`

**Status: Draft**, 18 December 2026. Shared objects, options and error codes are in [json-output.md](../json-output.md).

## Purpose

Split an image into tiles small enough that the agent's host will not resize them, and list where each tile sits in the source.

## Synopsis

Planned: `peekpx tile IMAGE --out-dir tiles/`

## Inputs

One image path.

## Options

| Option | Default | Meaning |
|---|---|---|
| `--out-dir DIR` | required | Directory for tiles. Created if missing. |
| `--size N` | 1024 | Tile width and height in source pixels. 1,024 px fits the Anthropic standard tier, OpenAI high detail and two by two Gemini tiles [I] ([fit profiles](../fit-profiles.md)). |
| `--fit PROFILE` | `none` | Choose the largest square tile size that fits the profile. Overrides `--size`. |
| `--overlap N` | 64 | Pixels shared between neighbouring tiles, so text on a boundary appears whole in one tile. Must be less than half of `--size`. |
| `--format` | `png` | `png` or `webp` (lossless). |
| `--max-tiles N` | 2,000 | Refuse to write more tiles than this. |
| Shared options | | `--force`, `--max-pixels`, `--no-orient`. |

## Result fields

| Field | Type | Meaning |
|---|---|---|
| `source` | image reference | |
| `tile_size` | integer | |
| `overlap` | integer | |
| `columns`, `rows` | integer | |
| `out_dir` | string | Absolute path. |
| `tiles` | array | One object per tile: `index`, `row`, `column`, `region` (in the source), `path`, `width`, `height`. Row-major order. |
| `fit` | fit check | For the largest tile, only with `--fit`. |

Edge tiles are smaller; they are never padded.

## File names

`tile-r{row}-c{column}.{ext}`, with row and column zero-padded to the digits needed for the largest index. Names are built from indices only, never from input content ([SECURITY.md](../../../SECURITY.md#output-paths)).

## Errors

`usage_error` (overlap too large), `file_not_found`, `unsupported_format`, `decode_failed`, `pixel_limit_exceeded`, `memory_limit_exceeded`, `too_many_outputs`, `output_exists` (any target tile exists), `output_not_writable`, `path_escape`.

## Limits

- v0.1 decodes the whole image. A 900-megapixel RGB image needs about 3.6 GB of memory [I], and `--max-pixels` must be raised explicitly because Pillow's default limit is 89,478,485 pixels [V] (https://pillow.readthedocs.io/en/stable/reference/Image.html).
- The command estimates memory before decoding and fails with `memory_limit_exceeded` rather than letting the system run out [I].
- Streaming tiles from formats that allow it (tiled TIFF, JPEG at reduced scale) is after v0.1 ([technical-image-safety.md](../../research/technical-image-safety.md#large-image-behaviour)).

## Open questions

- An overview image (the whole source shrunk to one fit) written alongside the tiles, so the agent can choose tiles to open.
- Memory budget default, and how to detect available memory on each platform without extra dependencies.

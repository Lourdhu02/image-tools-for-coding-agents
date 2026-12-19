# `convert`

**Status: Draft**, 18 December 2026. Shared objects, options and error codes are in [json-output.md](../json-output.md).

## Purpose

Turn an image into a format and size the agent's host accepts. Model APIs take PNG, JPEG, WebP and GIF, and Gemini also HEIC [V] ([research](../../research/technical-agent-image-limits.md)); TIFF, BMP and AVIF need converting first.

## Synopsis

Planned: `peekpx convert scan.tiff --out scan.png`

## Inputs

One image path.

## Options

| Option | Default | Meaning |
|---|---|---|
| `--out PATH` | required | Output file. Format from the extension: `.png`, `.jpg`, `.webp`. |
| `--quality N` | 90 | JPEG and lossy WebP quality, 1 to 100. |
| `--lossless` | on for PNG and WebP | Lossless WebP. |
| `--max-edge N` | none | Shrink so the longest side is at most N pixels. |
| `--fit PROFILE` | `none` | Shrink to the profile's size, and report the fit. |
| `--keep-metadata` | off | Keep EXIF and ICC data. Off by default. |
| Shared options | | `--force`, `--max-pixels`, `--no-orient`. |

## Result fields

| Field | Type | Meaning |
|---|---|---|
| `source` | image reference | Includes `file_bytes`. |
| `output` | output file | |
| `resized` | boolean | |
| `metadata_stripped` | boolean | |
| `fit` | fit check | Only with `--fit`. |

## Errors

`file_not_found`, `unsupported_format`, `decode_failed`, `pixel_limit_exceeded`, `format_dimension_limit` (for example WebP over 16,383 px [V], https://pillow.readthedocs.io/en/latest/reference/limits.html), `output_exists`, `output_not_writable`.

## Limits

- Animated inputs keep the first frame only, with a warning.
- JPEG output drops alpha onto white, with a warning.
- Heavy JPEG compression hurts text recognition [V] (https://platform.claude.com/docs/en/build-with-claude/vision), so the skill recommends PNG for screenshots.

## Open questions

- AVIF output, which depends on the installed Pillow build.

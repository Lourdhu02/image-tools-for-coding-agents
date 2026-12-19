# `inspect`

**Status: Draft**, 18 December 2026. Shared objects, options and error codes are in [json-output.md](../json-output.md).

## Purpose

Report what an image is and what each model tier will do to it, without writing any file. This is the first command an agent should run on an image it cannot read clearly.

## Synopsis

Planned: `peekpx inspect IMAGE`

## Inputs

One image path.

## Options

| Option | Default | Meaning |
|---|---|---|
| `--fit PROFILE` | all | Limit the `agent_view` list to one [fit profile](../fit-profiles.md). |
| `--metadata` | `summary` | `summary`, `full` or `none`. `full` adds every EXIF tag and text chunk, each cut to 1,000 characters. |
| Shared options | | `--max-pixels`, `--no-orient`. |

## Result fields

| Field | Type | Meaning |
|---|---|---|
| `image` | image reference | Format and oriented size. |
| `stored_width`, `stored_height` | integer | Size before orientation. |
| `exif_orientation` | integer or null | EXIF Orientation value, 1 to 8. |
| `mode` | string | Pillow mode, for example `"RGBA"`. |
| `has_alpha` | boolean | |
| `bit_depth` | integer | Bits per channel. |
| `frames` | integer | 1 for still images. |
| `animated` | boolean | |
| `file_bytes` | integer | |
| `dpi` | array of two numbers or null | As stored. |
| `icc_profile` | object | `present` (boolean) and `description` (string or null). |
| `metadata` | object | With `summary`: `has_gps`, `has_exif`, `camera` (string or null), `software` (string or null), `text_chunks` (count). |
| `agent_view` | array | One [fit check](../json-output.md#fit-check) per profile, for the whole image. |

`agent_view` is the point of the command: a `scale` well below 1 tells the agent to use `zoom` or `tile` [I].

## Errors

`file_not_found`, `unsupported_format`, `decode_failed`, `pixel_limit_exceeded`.

`inspect` reads the header first and reports `pixel_limit_exceeded` with the header size in `details`, without decoding pixels [I].

## Limits

- Reads headers and metadata only; does not decode pixel data, except to count frames where the format requires it.
- Metadata text is untrusted and always comes with a `metadata_untrusted` warning when present.

## Open questions

- Whether to report the dominant colours or a blank-image check. Out of scope unless asked for.

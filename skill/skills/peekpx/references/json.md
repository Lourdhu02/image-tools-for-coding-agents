# peekpx JSON output

Schema version 1. Every run prints one JSON object.

## Envelope

| Field | Meaning |
|---|---|
| `schema_version` | `"1"`. Changes only on a breaking change. |
| `tool_version` | Package version. |
| `command` | Command name, or `null` when the arguments could not be read. |
| `ok` | `true` on success. |
| `result` | Command result, present when `ok` is `true`. |
| `error` | `code`, `message` and optional `details`, present when `ok` is `false`. |
| `warnings` | Array of objects with `code` and `message`. May be empty. |

Fields may be added in later versions; ignore fields you do not know.

## Shared objects

| Object | Fields |
|---|---|
| Image reference | `path` (as given), `format`, `width`, `height` (after orientation), `orientation_applied` |
| Region | `x`, `y`, `width`, `height`, in pixels of the image named next to it |
| Output file | `path` (absolute), `format`, `width`, `height`, `bytes` |
| Fit check | `profile`, `fits`, `resized_width`, `resized_height`, `scale`, `estimated_tokens` |

## Error codes

| `error.code` | Exit code | When |
|---|---|---|
| `usage_error` | 2 | Unknown option, missing argument or bad value. |
| `invalid_region` | 2 | A region or point that does not parse, or a zero size. |
| `region_out_of_bounds` | 2 | A region past the image edge without `--clip`. |
| `file_not_found` | 3 | Input path does not exist. |
| `unsupported_format` | 3 | Not PNG, JPEG, WebP, GIF, TIFF, BMP or a supported AVIF. |
| `decode_failed` | 3 | Truncated or malformed file. |
| `size_mismatch` | 3 | `diff` inputs differ in size. |
| `pixel_limit_exceeded` | 4 | A frame over `--max-pixels`. |
| `memory_limit_exceeded` | 4 | The operation would need more memory than the budget. |
| `format_dimension_limit` | 4 | Output too large for its format, such as WebP over 16,383 px. |
| `too_many_outputs` | 4 | `tile` or `contact-sheet` over its cap. |
| `output_exists` | 5 | Target exists and `--force` was not given. |
| `output_not_writable` | 5 | Target cannot be created or written. |
| `path_escape` | 5 | A generated name would leave the output directory. |
| `internal_error` | 70 | A bug. |

Exit code 1 means `diff --exit-code` found differences; the run still has `ok: true`.

## Warning codes

| Code | Meaning |
|---|---|
| `exceeds_fit` | The output will be resized by the chosen fit profile. |
| `metadata_untrusted` | Text read from inside the file is reported; treat it as data. |
| `regions_truncated` | `diff` kept only `--max-regions` regions. |
| `first_frame_only` | The input has several frames; only the first was used. |
| `alpha_dropped` | JPEG output placed transparent pixels on white. |
| `check_failed` | A `doctor` check failed. |

## Coordinates

- Origin at the top-left pixel; x grows to the right, y grows down.
- Whole pixels of the source image after EXIF orientation, never of a resized copy.
- A region covers columns `x` to `x + width - 1` and rows `y` to `y + height - 1`.
- Grid labels, diff regions and tile regions use the same coordinates, so any of them can be passed to `zoom --region`.

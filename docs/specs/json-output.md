# JSON output

**Status: Draft**, 18 December 2026. Extends the rules in [CLI-CONTRACT.md](../CLI-CONTRACT.md#json-output-rules); where they differ, the CLI contract wins until this spec is agreed.

## Envelope

Every run prints exactly one JSON object to standard output.

| Field | Type | Present | Meaning |
|---|---|---|---|
| `schema_version` | string | Always | `"1"` for v0.1. |
| `tool_version` | string | Always | Package version, for example `"0.1.0"`. |
| `command` | string | Always | Command name, for example `"diff"`. `null` only when arguments could not be parsed far enough to know it. |
| `ok` | boolean | Always | `true` on success. |
| `result` | object | When `ok` is `true` | Command-specific; see each [command spec](README.md#commands). |
| `error` | object | When `ok` is `false` | See [Error object](#error-object). |
| `warnings` | array of objects | Always | May be empty. See [Warning object](#warning-object). |

Change from the CLI contract: `warnings` holds objects with a stable `code`, not plain strings, so agents can act on them without parsing text. To be agreed in milestone 0.

## Shared objects

### Image reference

Describes an input image.

| Field | Type | Meaning |
|---|---|---|
| `path` | string | Path as given by the user. |
| `format` | string | Detected format in upper case, for example `"PNG"`. Not the file extension. |
| `width` | integer | Width in pixels after orientation. |
| `height` | integer | Height in pixels after orientation. |
| `orientation_applied` | boolean | `true` if an EXIF orientation other than 1 was applied. |

### Region

| Field | Type | Meaning |
|---|---|---|
| `x` | integer | Left column, from 0. |
| `y` | integer | Top row, from 0. |
| `width` | integer | At least 1. |
| `height` | integer | At least 1. |

A region always refers to the oriented pixels of the image named next to it. It covers columns `x` to `x + width - 1` and rows `y` to `y + height - 1` ([coordinate conventions](../CLI-CONTRACT.md#coordinate-conventions)).

### Output file

Describes a file the command wrote.

| Field | Type | Meaning |
|---|---|---|
| `path` | string | Absolute path of the written file. |
| `format` | string | Format written. |
| `width` | integer | Pixels. |
| `height` | integer | Pixels. |
| `bytes` | integer | File size. |

### Fit check

Present when a command was given `--fit` ([fit-profiles.md](fit-profiles.md)).

| Field | Type | Meaning |
|---|---|---|
| `profile` | string | Profile name. |
| `fits` | boolean | `true` if the host will not resize the output. |
| `resized_width`, `resized_height` | integer | Size the host is expected to resize to. Equal to the output size when `fits` is `true`. |
| `scale` | number | `resized_width / width`, rounded to 4 decimals. |
| `estimated_tokens` | integer or null | Estimate from the profile's published formula; `null` if the profile has none. |

### Error object

| Field | Type | Meaning |
|---|---|---|
| `code` | string | Stable code from the table below. |
| `message` | string | Human text. Not stable; do not parse. |
| `details` | object | Optional. Machine-readable extras, for example the image size and the limit. |

### Warning object

| Field | Type | Meaning |
|---|---|---|
| `code` | string | Stable code, for example `exceeds_fit`, `metadata_untrusted`, `regions_truncated`. |
| `message` | string | Human text. |

## Error codes

| `error.code` | Exit code | When |
|---|---|---|
| `usage_error` | 2 | Unknown option, missing argument, bad value. |
| `invalid_region` | 2 | A region string that does not parse, or zero width or height. |
| `region_out_of_bounds` | 2 | A region past the image edge without `--clip`. |
| `file_not_found` | 3 | Input path does not exist. |
| `unsupported_format` | 3 | Format not on the accepted list, or not supported by the installed Pillow. |
| `decode_failed` | 3 | File is truncated or malformed. |
| `size_mismatch` | 3 | `diff` inputs differ in size. |
| `pixel_limit_exceeded` | 4 | Any frame over `--max-pixels`. |
| `memory_limit_exceeded` | 4 | Estimated memory for the operation over the configured budget. |
| `format_dimension_limit` | 4 | Output larger than the target format allows, for example WebP over 16,383 px. |
| `too_many_outputs` | 4 | `tile` or `contact-sheet` would exceed its file or input cap. |
| `output_exists` | 5 | Target exists and `--force` was not given. |
| `output_not_writable` | 5 | Cannot create or write the target. |
| `path_escape` | 5 | A generated name would land outside the output directory. |
| `internal_error` | 70 | A bug. The message asks the user to report it. |

Exit code 1 is reserved for `diff --exit-code` when images differ; that is a success with `ok: true`.

## Shared options

| Option | Default | Meaning |
|---|---|---|
| `--force` | off | Allow overwriting existing output files. |
| `--max-pixels N` | 89,478,485 | Largest pixel count per frame. Matches Pillow's default limit [V] (https://pillow.readthedocs.io/en/stable/reference/Image.html). Values above 1,000,000,000 are refused [I]. |
| `--no-orient` | off | Use stored pixels and ignore EXIF orientation. Every region then refers to stored pixels and `orientation_applied` is `false`. |

## Number and text rules

- Sizes and coordinates are integers. Ratios are numbers rounded to 4 decimals.
- Text taken from inside a file (metadata, PNG text chunks) is cut to 1,000 characters and reported with a `metadata_untrusted` warning, because it can carry text aimed at the agent ([SECURITY.md](../../SECURITY.md#metadata-and-private-screenshots)).
- Paths in `result` are absolute for files the tool wrote and as given for inputs.
- Keys are `snake_case`; field order follows the tables in each spec.

## Schema files

- One JSON Schema file per command for the full envelope, written in JSON Schema 2020-12, the default dialect in the MCP specification [V] (https://modelcontextprotocol.io/specification/latest/server/tools).
- Shipped inside the package in the `schemas` folder ([src/peekpx/schemas/README.md](../../src/peekpx/schemas/README.md)) and reused as MCP `outputSchema`.
- Every JSON snapshot test validates against its schema ([TESTING.md](../TESTING.md#json-snapshot-tests)).

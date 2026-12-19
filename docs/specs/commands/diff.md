# `diff`

**Status: Draft**, 18 December 2026. Shared objects, options and error codes are in [json-output.md](../json-output.md). Method in [ADR 0006](../../adr/0006-diff-method.md).

## Purpose

Compare two images of the same size and return the changed regions as a list of boxes with pixel counts. In a 2026 benchmark the best model found 40.7% of true changes between web-interface pairs by looking alone [V] (https://arxiv.org/abs/2605.29615); this command gives the agent the list instead.

## Synopsis

Planned: `peekpx diff before.png after.png`

## Inputs

Two image paths, BEFORE then AFTER.

## Options

| Option | Default | Meaning |
|---|---|---|
| `--threshold N` | 16 | Largest per-channel difference, 0 to 255, still treated as unchanged. To be tuned on fixtures in milestone 0. |
| `--cell N` | 8 | Cell size in pixels for grouping changed pixels into regions. |
| `--merge-gap N` | 1 | Join regions whose cells are within N cells of each other. |
| `--min-pixels N` | 4 | Drop regions with fewer changed pixels. |
| `--max-regions N` | 50 | Keep the N regions with most changed pixels; report if any were cut. |
| `--ignore X,Y,W,H` | none | Region to ignore, for example a clock. Repeatable. |
| `--out PATH` | none | Write a diff image: the AFTER image dimmed, changed pixels in colour, region boxes drawn and numbered by `id`. |
| `--exit-code` | off | Exit 1 when any region is found. |
| Shared options | | `--force` (for `--out`), `--max-pixels`, `--no-orient`. |

## Result fields

| Field | Type | Meaning |
|---|---|---|
| `before`, `after` | image reference | |
| `identical` | boolean | No pixel differs at all, before the threshold. |
| `changed_pixels` | integer | Pixels over the threshold, outside ignored regions. |
| `changed_ratio` | number | `changed_pixels` divided by all compared pixels. |
| `settings` | object | `threshold`, `cell`, `merge_gap`, `min_pixels`, `max_regions`, `ignore` (array of regions). |
| `regions` | array | Sorted by `changed_pixels`, largest first. |
| `regions[].id` | integer | 1-based, matches the number on the diff image. |
| `regions[].region` | region | Exact bounding box of the changed pixels, in AFTER coordinates. |
| `regions[].changed_pixels` | integer | |
| `regions[].density` | number | `changed_pixels` divided by the box area. |
| `regions[].max_delta` | integer | Largest per-channel difference inside the region. |
| `regions_truncated` | boolean | `true` if `--max-regions` cut the list; a `regions_truncated` warning is also added. |
| `output` | output file | Only with `--out`. |

Both images are compared as RGBA after orientation. A pixel that differs only in alpha counts as changed.

## Errors

`size_mismatch` (with both sizes in `details`), `invalid_region`, `file_not_found`, `unsupported_format`, `decode_failed`, `pixel_limit_exceeded`, `output_exists`, `output_not_writable`.

## Limits

- No anti-aliasing detection in v0.1; raise `--threshold` or `--min-pixels` for noisy pairs ([technical-diff-methods.md](../../research/technical-diff-methods.md#proposed-method-for-v01)).
- No alignment: a one-pixel shift of the whole page shows as a large change.

## Open questions

- Default exit code behaviour, also open in [CLI-CONTRACT.md](../../CLI-CONTRACT.md#exit-codes).
- Comparing images of different sizes by aligning top-left and reporting the extra area as a region.
- A cheap `--quick` mode that returns only `identical` and one union box.

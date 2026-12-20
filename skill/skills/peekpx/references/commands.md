# peekpx commands

Options marked shared are available on every command that writes or reads images: `--force` allows overwriting outputs, `--max-pixels N` sets the largest pixel count per frame (default 89,478,485, at most 1,000,000,000), and `--no-orient` uses stored pixels instead of the EXIF-oriented image.

## `inspect`

`peekpx inspect IMAGE`

| Option | Default | Meaning |
|---|---|---|
| `--fit PROFILE` | all | Report only this fit profile. |
| `--metadata LEVEL` | `summary` | `summary`, `full` or `none`. |
| `--max-pixels N` | 89,478,485 | Shared. |
| `--no-orient` | off | Shared. |

Result: `image`, `stored_width`, `stored_height`, `exif_orientation`, `mode`, `has_alpha`, `bit_depth`, `frames`, `animated`, `file_bytes`, `dpi`, `icc_profile`, `metadata`, `agent_view`. Reads headers only.

## `zoom`

`peekpx zoom IMAGE --region X,Y,W,H --out PATH`

| Option | Default | Meaning |
|---|---|---|
| `--region X,Y,W,H` | required | Region in source pixels. |
| `--out PATH` | required | `.png` or `.webp`, both lossless. |
| `--scale N` | 1 | Nearest-neighbour enlargement, 1 to 8. |
| `--clip` | off | Clip a region past the edge instead of failing. |
| `--fit PROFILE` | none | Add a fit check of the output. |
| `--grid STEP` | off | Draw a grid every STEP source pixels, labelled in source coordinates. |
| `--force` | off | Shared. |
| `--max-pixels N` | 89,478,485 | Shared. |
| `--no-orient` | off | Shared. |

Result: `source`, `region`, `clipped`, `scale`, `output`, and `fit` when asked.

## `tile`

`peekpx tile IMAGE --out-dir DIR`

| Option | Default | Meaning |
|---|---|---|
| `--out-dir DIR` | required | Created if missing. Tiles are named `tile-r{row}-c{column}`. |
| `--size N` | 1024 | Tile width and height in source pixels. |
| `--fit PROFILE` | none | Use the largest square tile that fits the profile. |
| `--overlap N` | 64 | Pixels shared by neighbouring tiles; less than half of the size. |
| `--format FORMAT` | `png` | `png` or `webp`, both lossless. |
| `--max-tiles N` | 2000 | Refuse to write more tiles. |
| `--force` | off | Shared. |
| `--max-pixels N` | 89,478,485 | Shared. |
| `--no-orient` | off | Shared. |

Result: `source`, `tile_size`, `overlap`, `columns`, `rows`, `out_dir`, `tiles` (each `index`, `row`, `column`, `region`, `path`, `width`, `height`), and `fit` when asked.

## `grid`

`peekpx grid IMAGE --out PATH`

| Option | Default | Meaning |
|---|---|---|
| `--out PATH` | required | `.png` or `.webp`. |
| `--step N` | auto | Spacing in source pixels; auto picks 50, 100, 200, 250, 500 or 1,000. |
| `--region X,Y,W,H` | whole image | Draw on a crop, labelled in source coordinates. |
| `--labels STYLE` | `edges` | `edges` or `none`. |
| `--colour COLOUR` | `auto` | `auto`, a colour name or `#rrggbb`. |
| `--force` | off | Shared. |
| `--max-pixels N` | 89,478,485 | Shared. |
| `--no-orient` | off | Shared. |

Result: `source`, `region`, `step`, `x_lines`, `y_lines`, `output`.

## `diff`

`peekpx diff BEFORE AFTER`

| Option | Default | Meaning |
|---|---|---|
| `--threshold N` | 16 | Largest per-channel difference, 0 to 255, still unchanged. |
| `--cell N` | 8 | Cell size for grouping changed pixels, 1 to 256. |
| `--merge-gap N` | 1 | Join regions within N cells. |
| `--min-pixels N` | 4 | Drop regions with fewer changed pixels. |
| `--max-regions N` | 50 | Keep the N largest regions. |
| `--ignore X,Y,W,H` | none | Area left out of the comparison; repeatable. |
| `--out PATH` | none | Write a diff image, `.png` or `.webp`. |
| `--exit-code` | off | Exit with 1 when any region is found. |
| `--force` | off | Shared. |
| `--max-pixels N` | 89,478,485 | Shared. |
| `--no-orient` | off | Shared. |

Result: `before`, `after`, `identical`, `changed_pixels`, `changed_ratio`, `settings`, `regions` (each `id`, `region`, `changed_pixels`, `density`, `max_delta`), `regions_truncated`, and `output` when written. Both images must have the same size.

## `contact-sheet`

`peekpx contact-sheet IMAGE IMAGE... --out PATH`

| Option | Default | Meaning |
|---|---|---|
| `--out PATH` | required | `.png` or `.webp`. |
| `--columns N` | auto | Auto picks the most square layout. |
| `--cell N` | 512 | Longest side of each cell; images are shrunk, never enlarged. |
| `--labels STYLE` | `index` | `index`, `name` or `none`. |
| `--fit PROFILE` | none | Warn if the profile will resize the sheet. |
| `--max-images N` | 100 | Refuse more inputs. |
| `--force` | off | Shared. |
| `--max-pixels N` | 89,478,485 | Shared. |
| `--no-orient` | off | Shared. |

Result: `output`, `columns`, `rows`, `cells` (each `index`, `source`, `cell_region`, `scale`), and `fit` when asked.

## `annotate`

`peekpx annotate IMAGE --box X,Y,W,H[:LABEL] --out PATH`

| Option | Default | Meaning |
|---|---|---|
| `--out PATH` | required | `.png` or `.webp`. |
| `--box X,Y,W,H[:LABEL]` | none | Rectangle drawn just outside the region; repeatable. |
| `--point X,Y[:LABEL]` | none | Marker; repeatable. |
| `--regions-from FILE` | none | Boxes from a saved `diff` result, labelled by `id`. |
| `--colour COLOUR` | `auto` | `auto` picks a colour that contrasts with the image. |
| `--line-width N` | 3 | Pixels. |
| `--force` | off | Shared. |
| `--max-pixels N` | 89,478,485 | Shared. |
| `--no-orient` | off | Shared. |

Result: `source`, `marks` (each `kind`, `region` or `x` and `y`, `label`), `output`. Labels are up to 80 characters; at most 500 marks.

## `blur`

`peekpx blur IMAGE --region X,Y,W,H --out PATH`

| Option | Default | Meaning |
|---|---|---|
| `--region X,Y,W,H` | required | Area to hide; repeatable. |
| `--out PATH` | required | `.png`, `.webp` or `.jpg`. |
| `--method METHOD` | `fill` | `fill` (solid box), `pixelate` or `gaussian`. |
| `--strength N` | 16 | Block size for `pixelate`, radius for `gaussian`. |
| `--clip` | off | Clip regions at the edge instead of failing. |
| `--force` | off | Shared. |
| `--max-pixels N` | 89,478,485 | Shared. |
| `--no-orient` | off | Shared. |

Result: `source`, `regions`, `method`, `output`, `metadata_stripped` (always `true`).

## `convert`

`peekpx convert IMAGE --out PATH`

| Option | Default | Meaning |
|---|---|---|
| `--out PATH` | required | `.png`, `.webp` or `.jpg`; the format comes from the extension. |
| `--quality N` | 90 | JPEG and lossy WebP quality, 1 to 100. |
| `--lossless`, `--no-lossless` | on for WebP | `--no-lossless` writes lossy WebP. |
| `--max-edge N` | none | Shrink so the longest side is at most N pixels. |
| `--fit PROFILE` | none | Shrink to the profile's size and report the fit. |
| `--keep-metadata` | off | Keep EXIF and ICC data. |
| `--force` | off | Shared. |
| `--max-pixels N` | 89,478,485 | Shared. |
| `--no-orient` | off | Shared. |

Result: `source` (with `file_bytes`), `output`, `resized`, `metadata_stripped`, and `fit` when asked. Animated inputs keep the first frame; JPEG output places transparent pixels on white.

## `doctor`

`peekpx doctor`

No options. Result: `python`, `platform`, `pillow`, `formats`, `features`, `limits`, `font`, `fit_profiles`, `mcp`, `checks`. Failed checks are also listed as `check_failed` warnings.

## Fit profiles

`anthropic-standard`, `anthropic-high`, `openai-high`, `openai-original`, `gemini`, `opencode-default` and `none`. Each describes the size rules of a model tier as published by its vendor, checked on 18 December 2026.

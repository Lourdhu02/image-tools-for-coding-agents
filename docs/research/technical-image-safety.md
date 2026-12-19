# Image safety and very large images

Checked on 18 December 2026. Marks are explained in [README.md](README.md#evidence-marks). This page feeds the threat model in [SECURITY.md](../../SECURITY.md#threat-model) and [ADR 0007](../adr/0007-dependency-policy.md).

## Pillow version and licence

- Pillow 13.0.0 was released on 16 October 2026. It requires Python 3.11 or later, dropped 3.10 and added 3.15 [V] (https://pypi.org/project/pillow/, https://pillow.readthedocs.io/en/stable/releasenotes/13.0.0.html).
- Licence: MIT-CMU [V].
- Wheels for CPython 3.13: 7.3 MB on Windows x86_64, 7.1 MB on manylinux, 4.9 MB on macOS arm64 [V] (https://pypi.org/project/pillow/).

## Decompression-bomb protection

Source: https://pillow.readthedocs.io/en/stable/reference/Image.html [V].

- `Image.MAX_IMAGE_PIXELS` defaults to 89,478,485 pixels, about 0.25 GB for 24-bit RGB [V].
- Above the limit Pillow warns with `DecompressionBombWarning`; above twice the limit it raises `DecompressionBombError` [V].
- The limit can be changed or set to `None`. Pillow's security notes advise against turning it off [S] (https://pillow.readthedocs.io/en/stable/_sources/handbook/security.rst.txt).
- A 900-megapixel image fails under the default, so the tool needs an explicit, bounded way to raise the limit [I].
- A 2026 advisory reports the check applied only to the first frame, so multi-frame formats could bypass it through `seek()` [S] (https://advisories.gitlab.com/pypi/pillow/CVE-2026-96636/). Pillow 13.0.0 lists bomb-check bypasses among its fixes [V].

## Other Pillow limits

Source: https://pillow.readthedocs.io/en/latest/reference/limits.html and https://pillow.readthedocs.io/en/stable/handbook/image-file-formats.html [V].

| Limit | Value | Mark |
|---|---|---|
| Single allocation | 2 GB | [V] |
| Width | 2^29 px for RGB, 2^31 for L | [V] |
| Memory-mapped segment | 2 GB, about 0.5 gigapixels of RGB | [V] |
| WebP dimensions | 16,383 x 16,383 px | [V] |
| PNG text chunk | `MAX_TEXT_CHUNK` 1 MB, `MAX_TEXT_MEMORY` 64 MB | [V] |
| Truncated files | Rejected unless `ImageFile.LOAD_TRUNCATED_IMAGES` is set | [V] |
| TIFF | Striped and tiled TIFF read; BigTIFF write since 11.1.0; BigTIFF read not stated | [V] |
| AVIF | Read and write (8-bit save); in wheels since 11.3.0 except Windows ARM64 and iOS | [V] for support, [S] for wheel coverage (https://hugovk-pillow.readthedocs.io/en/latest/releasenotes/11.3.0.html) |

## Large-image behaviour

- `Image.open` is lazy; pixels are decoded on first use [V] (https://pillow.readthedocs.io/en/stable/reference/Image.html).
- `crop()` has not been lazy since Pillow 3.4.0 [V]. For most formats, cropping decodes the whole image first [I].
- `draft()` decodes JPEG and MPO at 1/2, 1/4 or 1/8 scale [V]. `reduce()` and `thumbnail()` shrink by integer factors or to a box [V].
- Pillow stores RGB at 4 bytes per pixel, so a 900-megapixel image needs about 3.6 GB in memory [I].
- pyvips 3.2.0 (MIT) with `pyvips-binary` 8.18.8 (LGPL-3.0-or-later, about 8 MB wheels) streams large images on demand [V] (https://pypi.org/project/pyvips/, https://pypi.org/project/pyvips-binary/).
- tifffile (BSD-3-Clause) reads single tiles of tiled and BigTIFF files; it is tested on Python 3.12 to 3.15 [V] (https://github.com/cgohlke/tifffile).

## EXIF orientation

- `ImageOps.exif_transpose` rotates or flips by the EXIF Orientation tag and removes the tag [V] (https://pillow.readthedocs.io/en/stable/reference/ImageOps.html).
- Agents see the oriented image in most viewers and hosts [I], so coordinates should refer to the oriented image by default, with stored size reported too.

## Decoder vulnerabilities

| Advisory | Summary | Fixed in | Source | Mark |
|---|---|---|---|---|
| CVE-2023-50447 | Code execution through `ImageMath.eval` environment | 10.2.0 | https://pillow.readthedocs.io/en/stable/releasenotes/10.2.0.html | [V] |
| CVE-2024-28219 | Buffer overflow in `_imagingcms` | 10.3.0 | https://security-tracker.debian.org/tracker/pillow | [S] |
| CVE-2025-48379 | Heap overflow when writing DDS | 11.3.0 | https://nvd.nist.gov/vuln/detail/CVE-2025-48379 | [S] |
| Pillow 13.0.0 fixes | About 35 issues: a JPEG decoder overflow, a bundled OpenJPEG heap overflow, several decompression-bomb bypasses (MPO, DCX, GIF, APNG, EPS and others) | 13.0.0 | https://pillow.readthedocs.io/en/stable/releasenotes/13.0.0.html | [V] |
| GitHub advisories, October to November 2026 | Ten advisories, for example a libopenjp2 heap overflow and a TIFF EXIF memory denial of service | 13.0.0 | https://github.com/python-pillow/Pillow/security/advisories | [V] |

## What this means for the design

- Require Pillow 13.0 or later [I].
- Accept a short list of input formats (PNG, JPEG, WebP, GIF, TIFF, BMP, and AVIF when the build supports it) and refuse others, including JPEG 2000, EPS, DDS and the other formats that carried recent advisories [I].
- Turn the bomb warning into an error, check the pixel count of every frame, and expose `--max-pixels` with a fixed ceiling rather than `None` [I].
- Do not set `LOAD_TRUNCATED_IMAGES`; report truncated files as input errors [I].
- Write WebP only within 16,383 px [V], and say so in the error.
- For images above the memory budget, v0.1 states the limit honestly; streaming tiles through pyvips is a later optional extra [I].
- Never put text from metadata or PNG chunks into file names, and mark it as untrusted in JSON [I].

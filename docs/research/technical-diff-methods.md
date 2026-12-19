# Image-diff methods

Checked on 18 December 2026. Marks are explained in [README.md](README.md#evidence-marks). The decision drawn from this page is [ADR 0006](../adr/0006-diff-method.md).

What `diff` needs: a list of separate changed regions with bounding boxes and pixel counts, as JSON, on screenshots up to a few thousand pixels a side, on three operating systems, with light dependencies.

## Libraries and methods

| Option | Licence | Language and weight | Output | Anti-aliasing | Mark and source |
|---|---|---|---|---|---|
| pixelmatch | ISC | JavaScript, no dependencies, a few hundred lines. v8.0.0 moved colour distance to OKLab and added `windowSize` and `ignoreMask` | Mismatch count and optional diff image; no regions | Detects and ignores anti-aliased pixels by default (`includeAA` turns that off) | [V] https://github.com/mapbox/pixelmatch, https://github.com/mapbox/pixelmatch/releases |
| pixelmatch-py | ISC | Python, 0.4.0 of 7 March 2026, 9.7 kB pure wheel, no required dependencies, Pillow optional. Python 3.10 or later | Mismatch count and optional diff image; no regions | `includeAA` option | [V] https://pypi.org/project/pixelmatch/, https://github.com/whtsky/pixelmatch-py |
| odiff | MIT | Zig with SIMD; CLI plus Node bindings; no Python binding | Count, percentage, diff PNG, changed row and column indexes (one overall box, not separate regions) | `antialiasing` option; `ignoreRegions` | [V] https://github.com/dmtrKovalenko/odiff |
| SSIM in scikit-image | BSD | 0.26.0 of 20 December 2025; wheels 11.9 to 13.7 MB; pulls in numpy, scipy, networkx, imageio, tifffile and more | Mean SSIM and a per-pixel map with `full=True`; regions need your own threshold and labelling | Not applicable; structural measure | [V] https://scikit-image.org/docs/stable/api/skimage.metrics.html, https://pypi.org/project/scikit-image/ |
| imagehash | BSD-2-Clause | 5.0.3 of 13 December 2026; depends on Pillow, numpy, scipy | Similar or not; no regions | Not applicable | [V] https://pypi.org/project/ImageHash/ |
| Pillow `ImageChops.difference` and `getbbox` | MIT-CMU | Already the decoding dependency | Absolute difference image; `getbbox` gives one box around all non-zero pixels | None | [V] https://pillow.readthedocs.io/en/stable/reference/ImageChops.html, https://pillow.readthedocs.io/en/stable/reference/Image.html |
| OpenCV headless (`absdiff` and contours) | Apache-2.0; wheels bundle LGPL FFmpeg | Wheels 25.8 to 63.7 MB | Separate region boxes through contours | None built in | [V] for package facts https://pypi.org/project/opencv-python-headless/; [I] for the API |
| numpy with `scipy.ndimage.label` | BSD | scipy wheels 20.5 to 36.6 MB; numpy 5.5 to 15.7 MB. numpy 2.5 and scipy 1.18 require Python 3.12 or later | `label` and `find_objects` give a box per connected region; 4-connectivity by default | None built in | [V] https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.label.html, https://pypi.org/project/scipy/, https://numpy.org/doc/2.5/release/2.5.0-notes.html |

## Findings

- None of the light libraries returns separate regions. pixelmatch and odiff give counts and images; Pillow gives one union box [V].
- The tools that do return regions need scipy or OpenCV, which add 20 to 64 MB of wheels [V].
- numpy 2.5 dropped Python 3.11 [V]. A numpy-based core would either drop 3.11 or resolve an older numpy there [I].
- The one agent-facing diff with region JSON (chickencoder/agent-image-diff) groups changes into regions and labels them, which confirms the output shape agents want [V] (https://github.com/chickencoder/agent-image-diff).
- dsh-vision-router reports the worst cells of a fixed 8 x 8 grid [V] (https://github.com/ysr666/dsh-vision-router). That is coarse on a 4K screenshot, where each cell is 480 x 270 px [I].

## Proposed method for v0.1

All of this is inference [I]; it needs a benchmark in milestone 0.

1. Decode both images with Pillow, apply EXIF orientation, convert to RGBA.
2. Take the per-channel absolute difference with `ImageChops.difference`, then the largest channel per pixel.
3. Threshold it into a 1-bit changed mask. The threshold is a per-channel difference from 0 to 255.
4. Reduce the mask onto a grid of square cells (default 8 px). A cell is changed if any pixel in it changed.
5. Join changed cells that touch, including diagonally, and cells within a merge gap, using a small union-find over cells in pure Python. A 3840 x 2160 image has 129,600 cells of 8 px, which is small enough.
6. For each group, crop the mask to the group's cells, take the exact bounding box with `getbbox` and the exact changed-pixel count from the histogram.
7. Drop regions below a minimum pixel count, sort by changed pixels, cap the list, and report whether it was cut.

Why: it gives separate regions with exact boxes, needs only Pillow, keeps Python 3.11, and every step is plain enough to test by hand on tiny images.

Deferred: pixelmatch-style anti-aliasing detection. Its ISC licence allows a reimplementation with the notice kept [V]. Add it as an option once golden tests show anti-aliasing noise in real screenshot pairs. An SSIM mode can come later as an optional extra.

## Open questions

- Speed on a 3840 x 2160 pair and on a 100-megapixel pair, measured on all three operating systems.
- Default threshold: pixelmatch's default is expressed in a different colour space, so it cannot be copied as a number [I].
- Whether a perceptual colour distance is worth its cost for screenshots, where most changes are large and exact.

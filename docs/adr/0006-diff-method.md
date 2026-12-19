# 0006. Diff by thresholded pixel difference grouped on a cell grid

- Status: Accepted (2026-12-19)
- Date: 2026-12-18
- Issue: none yet

## Context

`diff` must return separate changed regions with boxes and pixel counts ([spec](../specs/commands/diff.md)). The research on 18 December 2026 ([technical-diff-methods.md](../research/technical-diff-methods.md)) found:

- pixelmatch, pixelmatch-py and odiff return counts and diff images, not separate regions [V].
- Pillow's `ImageChops.difference` plus `getbbox` gives one union box [V].
- Region output from a library needs scipy or OpenCV, 20 to 64 MB of wheels [V]; numpy 2.5 and scipy 1.18 need Python 3.12 or later [V].
- Agent-facing diffs that exist return region lists, which confirms the shape [V] (https://github.com/chickencoder/agent-image-diff).

## Decision

Compute the per-pixel difference with Pillow, threshold it per channel, reduce the mask onto square cells (default 8 px), join touching cells with a small union-find in Python, then take each group's exact box and pixel count from the mask. Details and defaults are in the spec. Anti-aliasing detection, in the style of pixelmatch (ISC), is deferred until tests show it is needed.

## Consequences

- No dependency beyond Pillow ([ADR 0007](0007-dependency-policy.md)); Python 3.11 stays supported.
- Each step can be checked by hand on images a few pixels wide.
- Results depend on `--cell` and `--merge-gap`; both are reported in `settings` so output is reproducible.
- Speed in Python on large images is unproven. Milestone 0 must benchmark a 3840 x 2160 pair and a 100-megapixel pair on all three operating systems; if too slow, revisit numpy as a dependency.
- Anti-aliased text edges may show as small regions; `--min-pixels` and `--threshold` are the v0.1 answer.

## Alternatives considered

- numpy with `scipy.ndimage.label`: faster and well tested, but about 35 MB of scipy wheels and no Python 3.11 in current releases [V].
- OpenCV `absdiff` with contours: 26 to 64 MB wheels with bundled LGPL FFmpeg [V].
- Wrapping odiff: no Python binding and no region list [V].
- SSIM from scikit-image: heavy dependency tree and no regions without extra work [V]; possible later as an optional mode.
- Perceptual hashes: answer "similar or not", not where [V].

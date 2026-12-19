# golden

**Status: Planned.** See [Golden-image tests](../../docs/TESTING.md#golden-image-tests).

## What goes here

For each command that writes an image (`zoom`, `tile`, `grid`, `contact-sheet`, `annotate`, `blur`, `convert`, and `diff --out`), the expected output images and the tests that compare against them.

## Rules

- Exact match for pixel copies (crops, tiles, lossless conversion).
- Stated tolerance for drawing and resampling: largest per-channel difference and largest fraction of differing pixels, in the test.
- A changed golden image needs before and after images in the pull request and a reason.
- Expected images are PNG, metadata stripped, as small as the test allows.

## Naming rules

`<command>/<case>.png`, for example `grid/auto-step-1440x900.png`. The case name matches the test name.

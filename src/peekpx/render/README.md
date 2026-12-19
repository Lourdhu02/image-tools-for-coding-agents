# render

**Status: Planned.** No code yet. Implements the drawing in [grid.md](../../../docs/specs/commands/grid.md), [annotate.md](../../../docs/specs/commands/annotate.md), [contact-sheet.md](../../../docs/specs/commands/contact-sheet.md), [blur.md](../../../docs/specs/commands/blur.md) and the diff image in [diff.md](../../../docs/specs/commands/diff.md).

## What goes here

- Grid lines and edge labels in source coordinates.
- Boxes, points and labels with contrasting outlines.
- Contact sheet assembly.
- Fill, pixelate and Gaussian hiding of regions.
- The diff image: dimmed AFTER image, coloured changed pixels, numbered boxes.
- Font loading.

## Fonts

- Use a font that gives identical output on Linux, macOS and Windows: either one bundled in the package or one built into Pillow ([PLATFORMS.md](../../../docs/PLATFORMS.md#platform-specific-risks-to-test)). Never a system font.
- A bundled font must have a licence that allows redistribution (for example SIL Open Font License), with its licence file shipped next to it and listed in the package notices.
- Font files go in a `fonts` folder here, added with the first code that needs them.

## Rules

- Drawing functions take a decoded image and layout data from `tiling` or `diff`, and return a new image. They never open or save files.
- Golden-image tests cover every drawing function ([TESTING.md](../../../docs/TESTING.md#golden-image-tests)).

## Naming rules

Modules by output: `grid_overlay`, `marks`, `contact_sheet`, `redact`, `diff_image`, `fonts`.

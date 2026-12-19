# unit

**Status: Planned.** See [Unit tests](../../docs/TESTING.md#unit-tests).

## What goes here

Tests for `core`, `diff` and `tiling`: region parsing and bounds, orientation handling, tile and grid layout, fit-profile estimates, cell grouping and region extraction in `diff`, error codes.

## Rules

- Build images in the test, a few pixels wide, so the expected answer can be worked out by hand.
- No files on disk except through a temporary directory fixture.
- The Anthropic fit estimate must reproduce 1920 x 1080 to 1456 x 819 ([fit-profiles.md](../../docs/specs/fit-profiles.md#resize-rule-used-for-estimates)).

## Naming rules

`test_<module>.py`, for example `test_regions.py`, `test_cells.py`, `test_fit_profiles.py`.

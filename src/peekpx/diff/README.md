# diff

**Status: Planned.** No code yet. Implements the method in [ADR 0006](../../../docs/adr/0006-diff-method.md) for [diff.md](../../../docs/specs/commands/diff.md).

## What goes here

- Per-pixel difference and threshold into a changed mask, with ignored regions removed.
- Reduction of the mask onto cells.
- Grouping of changed cells (union-find, 8-connectivity, merge gap).
- Exact box, changed-pixel count, density and largest difference per group.
- Sorting, `--min-pixels` and `--max-regions`.
- Drawing data for the diff image (which pixels and boxes to colour); the drawing itself is in `render`.

## Rules

- Pure functions on decoded images; no file access.
- Every step has a unit test on images a few pixels wide where the answer can be worked out by hand.
- Any new dependency here needs an ADR ([ADR 0007](../../../docs/adr/0007-dependency-policy.md)).
- If anti-aliasing detection is added, credit pixelmatch (ISC) in the module and in the licence notices.

## Naming rules

Modules by step: `mask`, `cells`, `regions`.

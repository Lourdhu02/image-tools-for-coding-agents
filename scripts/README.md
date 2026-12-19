# scripts

**Status: Planned.** No scripts yet.

## What goes here

Maintainer and contributor helpers that are not part of the package:

- generating synthetic fixtures and hostile files for [tests/fixtures/](../tests/fixtures/README.md) and [tests/hostile/](../tests/hostile/README.md);
- generating the skill's `references/` files from the command specs and schemas;
- the diff benchmark that [ADR 0006](../docs/adr/0006-diff-method.md) asks for;
- checking the fit-profile numbers against the [research](../docs/research/technical-agent-image-limits.md) before a release.

## Rules

- Run with `uv run scripts/<name>.py` from the repository root.
- Standard library and the project's own dependencies only; anything else needs a note in the script's README entry.
- No network access, except a script whose only job is checking vendor pages, and it must say so in its name.
- Scripts never write outside the repository.

## Naming rules

Verb first, lowercase with hyphens or underscores: `make_fixtures.py`, `build_skill_references.py`, `bench_diff.py`.

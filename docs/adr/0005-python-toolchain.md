# 0005. Python with uv, ruff, mypy and pytest

- Status: Accepted
- Date: 2026-12-18

## Context

[PLAN.md](../../PLAN.md) builds on earlier Python and Pillow work, and its packaging recipe favours Python scripts that run with `uv run`. Contributors need one obvious way to set up, check and release the project.

## Decision

- Python 3.11 to 3.13 ([PLATFORMS.md](../PLATFORMS.md)).
- uv for environments, the committed `uv.lock`, and builds.
- ruff for formatting and linting, mypy for type checks, pytest for tests.
- PyPI releases through trusted publishing from a tagged GitHub Actions run, with build provenance attestations ([RELEASES.md](../RELEASES.md#publishing)).

Whether the core depends on Pillow is a separate decision, still open ([ARCHITECTURE.md](../ARCHITECTURE.md#open-questions)).

## Consequences

- One install command (`uv tool install`) for users and one setup command (`uv sync`) for contributors.
- CI and local checks run the same commands ([DEVELOPMENT.md](../DEVELOPMENT.md#local-checks)).
- Contributors need uv installed.

## Alternatives considered

- pip with requirements files: no lock file across platforms by default, more setup steps.
- Separate formatter and linter tools: more configuration for the same result.

# Development workflow

The commands in this guide are the ones CI runs ([.github/workflows/ci.yml](../.github/workflows/ci.yml)).

## Project rules

- Work inside this repository only. Sibling checkouts on the maintainer's machine are separate projects.
- Read README.md, PLAN.md and RESEARCH.md before changing scope. Research notes contain unverified claims and dated estimates; verify a claim before using it as a product promise.
- Keep image operations local. Make dimensions and coordinate conventions explicit in code, JSON and docs.
- Never publish credentials, private images or screenshots, datasets or model weights without the rights to them, or employer material.

## Tooling

| Purpose | Tool |
|---|---|
| Python versions, environments, lock file, builds | [uv](https://docs.astral.sh/uv/) |
| Formatting and linting | [ruff](https://docs.astral.sh/ruff/) |
| Type checking | mypy |
| Tests | pytest |

Configuration for ruff, mypy and pytest will live in `pyproject.toml`. mypy must be configured with the paths to check, so that `uv run mypy` works without arguments.

## Setup

Install uv, then from the repository root:

```sh
uv sync              # create .venv and install the project with dev dependencies
uv run peekpx --help # run the CLI from the working tree
```

`uv.lock` is committed. Change dependencies with `uv add` or `uv remove`, never by editing the lock file by hand.

## Local checks

These match [.github/workflows/ci.yml](../.github/workflows/ci.yml). Run them before pushing:

```sh
uv run ruff format --check .
uv run ruff check .
uv run mypy
uv run pytest
```

`uv run ruff format .` and `uv run ruff check --fix .` apply fixes. mypy checks `src` and `tests` in strict mode, as set in `pyproject.toml`.

The tests generate their images in a temporary directory; they need no fixtures, network or real screenshots. After an intended change to JSON output, rewrite the snapshots and review the diff before committing:

```sh
PEEKPX_UPDATE_SNAPSHOTS=1 uv run pytest tests/snapshots
git diff tests/snapshots
``` CI also checks relative links in Markdown with lychee; see [.github/workflows/docs.yml](../.github/workflows/docs.yml).

## Branches and parallel work

- `main` is the integration branch and should stay releasable once software exists.
- Use short-lived `feat/<topic>`, `fix/<topic>`, `docs/<topic>` or `chore/<topic>` branches, each with one purpose.
- Use a separate Git worktree for parallel tasks. Do not share a working tree between active branches.
- Create `release/vX.Y` only when a supported release line needs backports. Do not keep an idle release branch.
- Tag published versions as `vX.Y.Z`. Do not move a published tag.

Example from the repository root:

```sh
git fetch origin
git switch main
git pull --ff-only
git worktree add .worktrees/issue-123 -b fix/issue-123 main
git worktree list
```

Run checks and commit inside `.worktrees/issue-123`. After the pull request is merged and the worktree has no uncommitted changes:

```sh
git worktree remove .worktrees/issue-123
git branch -d fix/issue-123
git worktree prune
```

The `.worktrees/` directory is ignored. Each worktree needs its own `uv sync`. Use `git status` before switching or removing a worktree.

## Commits

Use [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/). Pull requests are squash-merged, so the pull request title is the commit message on `main` and must follow the same format.

Types: `feat`, `fix`, `docs`, `test`, `refactor`, `perf`, `build`, `ci`, `chore`.

Scopes match the area labels: `cli`, `json`, `diff`, `tiling`, `skill`, `mcp`, `packaging`. A scope is optional.

Breaking changes add `!` (`feat(json)!: rename regions to changed_regions`) and a `BREAKING CHANGE:` footer explaining the migration. Any change to JSON field names, types or meaning counts; see [CLI-CONTRACT.md](CLI-CONTRACT.md#what-counts-as-a-breaking-change).

### Maintainer commit identity

Commits by the maintainer must use the `Lourdhu02` identity. Before committing, check:

```sh
git var GIT_AUTHOR_IDENT
git var GIT_COMMITTER_IDENT
```

Both must show the intended `Lourdhu02` name and email. Set them in this repository's local config if needed. Never rely on the machine's global Git author and never change global Git configuration for this project.

## Pull requests

A change should have a clear problem, a focused diff, relevant tests and updated documentation. Prefer a small follow-up pull request to unrelated cleanup in the same diff. Resolve review comments before merging. Do not merge if required checks fail.

### Repository settings for `main`

When the repository is on GitHub, configure a ruleset for `main`: require a pull request, squash merge only, no force pushes, no deletion. Require the `detect` check from the CI workflow and the `links` check from the Docs workflow now. Require the lint and test jobs as well; they run on every push now that `pyproject.toml` exists. A solo maintainer cannot get a second reviewer, so self-review the diff in the pull request before merging. Restrict who can push `v*` tags.

## Backports and conflicts

Fix the current `main` first. If a supported release line also needs the fix, cherry-pick the reviewed commit to a branch from `release/vX.Y`, run that line's checks, and open a separate backport pull request. Resolve conflicts in the backport branch and record any behaviour differences. Do not merge one release branch into another.

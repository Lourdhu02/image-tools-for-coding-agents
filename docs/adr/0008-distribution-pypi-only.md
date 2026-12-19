# 0008. Distribute on PyPI only for v0.1

- Status: Accepted (2026-12-19)
- Date: 2026-12-18
- Issue: none yet

## Context

PLAN.md mentions builds for three operating systems, and [PLATFORMS.md](../PLATFORMS.md) left open whether that means wheels or standalone executables. The research on 18 December 2026 ([technical-distribution.md](../research/technical-distribution.md)) found:

- `uvx` runs a PyPI tool in a temporary environment and `uv tool install` puts it on PATH [V] (https://docs.astral.sh/uv/guides/tools/).
- Trusted publishing and PEP 740 attestations work from GitHub Actions with no stored token [V] (https://docs.pypi.org/trusted-publishers/, https://docs.pypi.org/attestations/).
- Unsigned Windows executables meet SmartScreen with no reputation [S]; macOS notarisation needs a paid developer account [S]; one-file PyInstaller builds unpack on every start and attract antivirus false positives [V][W].
- PyOxidizer is no longer actively developed [S].

## Decision

Release v0.1 as a pure Python wheel and sdist on PyPI through trusted publishing, with attestations. Document `uv tool install peekpx` and `uvx peekpx` first and pipx second. Build no standalone executables for v0.1.

"Builds for three operating systems" in PLAN.md now means: the same wheel, tested in CI and installed from PyPI on Linux, macOS and Windows before release ([PLATFORMS.md](../PLATFORMS.md#what-supported-means)).

## Consequences

- No signing certificates, notarisation or per-platform build jobs.
- Users need Python tooling; uv can install Python itself [I].
- The skill can call `uvx peekpx@<version>` when the command is not installed.
- If users without Python ask for binaries, a new ADR can add them; the release workflow would then need signing and a test pass per platform.

## Alternatives considered

- PyInstaller one-file builds: startup cost, antivirus friction, three build hosts [V][W].
- Nuitka: needs a C compiler; key guidance is in its paid tier [V].
- An npm wrapper like ffmpeg-skill's `npx` installer [V] (https://github.com/kajisho5/ffmpeg-skill): reaches JavaScript users, but adds a second registry to secure. Possible after launch.

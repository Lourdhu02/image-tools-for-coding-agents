# Platforms

**Status: Planned.** No release exists, so nothing is supported yet. Updated after the [research of 18 December 2026](research/README.md).

PLAN.md calls for builds for three operating systems. Following [ADR 0008](adr/0008-distribution-pypi-only.md) (proposed), that means one pure wheel on PyPI, tested on each system; no standalone executables in v0.1. The planned matrix for v0.1:

| Operating system | Architecture | Python 3.11 | Python 3.12 | Python 3.13 |
|---|---|---|---|---|
| Linux (Ubuntu runner in CI) | x86_64 | Planned | Planned | Planned |
| macOS (GitHub-hosted runner) | arm64 | Planned | Planned | Planned |
| Windows (GitHub-hosted runner) | x86_64 | Planned | Planned | Planned |

Other combinations may work but are not tested.

## What "supported" means

A platform and Python version are supported for a release when:

1. The full test suite passes on it in CI for the release commit.
2. The release candidate has been installed from PyPI with `uv tool install` and run through `doctor` and one end-to-end command on it.
3. Bugs reported on it are treated as bugs, not as requests.

Platforms that are not supported can still receive fixes from contributors, but the maintainer will not test them.

## Dependency facts that shape the matrix

| Fact | Effect | Mark |
|---|---|---|
| Pillow 13.0.0 needs Python 3.11 or later and has wheels for 3.11 to 3.15 | Python 3.11 to 3.13 stay possible; 3.14 and 3.15 can be added without dependency changes | [V] https://pypi.org/project/pillow/ |
| numpy 2.5 and scipy 1.18 need Python 3.12 or later | A reason to keep them out of the core ([ADR 0007](adr/0007-dependency-policy.md)) | [V] https://numpy.org/doc/2.5/release/2.5.0-notes.html, https://pypi.org/project/scipy/ |
| AVIF is in Pillow wheels since 11.3.0, except Windows ARM64 | AVIF support is reported by `doctor`, not promised | [S] https://hugovk-pillow.readthedocs.io/en/latest/releasenotes/11.3.0.html |
| uv tool on Windows supports only `.ps1`, `.cmd` and `.bat` legacy scripts | The entry point must be a normal console script | [V] https://docs.astral.sh/uv/guides/tools/ |

## Platform-specific risks to test

- Path handling: Windows drive letters, backslashes, spaces and non-ASCII names in input and output paths.
- Line endings in JSON written to files.
- Font availability for `grid`, `annotate` and `contact-sheet` labels. A bundled or built-in font avoids depending on what the system has.
- Colour profiles and how each platform's screenshots embed them.
- Memory: a 900-megapixel RGB image needs about 3.6 GB decoded [I]; tests for very large images run only where the runner has the memory, and the command must fail with `memory_limit_exceeded` elsewhere.
- WebP output is limited to 16,383 px a side on every platform [V] (https://pillow.readthedocs.io/en/latest/reference/limits.html).

## Python versions

Support follows the versions CI tests. When a Python version reaches end of life, support for it is dropped in the next minor release and noted in the changelog. Adding 3.14 and 3.15 to the matrix is open; Pillow already supports both [V].

## Standalone executables

Not in v0.1 ([ADR 0008](adr/0008-distribution-pypi-only.md)). Unsigned Windows executables start with no SmartScreen reputation [S], macOS notarisation needs a paid developer account [S], and one-file builds have startup and antivirus costs [V][W]. Details in [technical-distribution.md](research/technical-distribution.md). If they are added later, they need their own signing, attestation and testing steps in [RELEASES.md](RELEASES.md).

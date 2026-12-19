# 0007. Pillow is the only runtime dependency

- Status: Accepted (2026-12-19)
- Date: 2026-12-18
- Issue: none yet

## Context

[ARCHITECTURE.md](../ARCHITECTURE.md#open-questions) left open whether the core uses Pillow or only the standard library. PLAN.md's packaging recipe favours scripts that use only the standard library or run with `uv run`. The research on 18 December 2026 found:

- The standard library cannot decode PNG, JPEG or WebP pixels, so a standard-library-only core would have to ship its own decoders [I].
- Pillow 13.0.0 (16 October 2026, MIT-CMU) supports Python 3.11 to 3.15 with wheels of 4.9 to 7.3 MB [V] (https://pypi.org/project/pillow/).
- Pillow 13.0.0 fixed about 35 security issues, including several decompression-bomb bypasses [V] (https://pillow.readthedocs.io/en/stable/releasenotes/13.0.0.html).
- numpy 2.5 and scipy 1.18 need Python 3.12 or later [V] ([technical-diff-methods.md](../research/technical-diff-methods.md)).
- The diff method in [ADR 0006](0006-diff-method.md) needs only Pillow.
- Skills on the Claude API run without network or package installs [V] (https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview), so fewer dependencies mean fewer install failures [I].

## Decision

- Runtime dependency: `pillow>=13.0`, nothing else.
- Optional extras, each added only when its feature ships: `mcp` (the MCP Python SDK, MIT) for the server; later perhaps `vips` (pyvips with pyvips-binary, LGPL) for streaming very large images.
- No numpy, scipy, OpenCV or scikit-image in the core.
- Raise the Pillow floor when a Pillow security release affects a format the tool accepts.
- Every new runtime dependency needs a new ADR stating licence, wheel size and platforms.

## Consequences

- One compiled dependency with wheels on all three platforms; the package itself is a pure wheel.
- Python 3.11 to 3.13 stay supported, as [ADR 0005](0005-python-toolchain.md) says.
- Some operations are slower in Python than in numpy; milestone 0 benchmarks decide whether that matters.
- Pillow's `MAX_IMAGE_PIXELS` and its decoders are the security boundary; see [SECURITY.md](../../SECURITY.md#decoding-untrusted-images).

## Alternatives considered

- Standard library only: no pixel decoding for the formats agents receive.
- Pillow plus numpy: faster array work, but numpy 2.5 drops Python 3.11 and adds 5.5 to 15.7 MB per platform [V].
- pyvips as the core: streams very large images, but LGPL binaries and a less familiar API for contributors [V].

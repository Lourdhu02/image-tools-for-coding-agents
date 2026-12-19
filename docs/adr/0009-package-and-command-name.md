# 0009. Name the package, command, skill and plugin `peekpx`

- Status: Accepted (2026-12-19)
- Date: 2026-12-18
- Issue: none yet

## Context

The command and PyPI names were open ([ROADMAP.md](../../ROADMAP.md#milestone-0-contracts-before-code)). The name has to work as a PyPI package, a shell command, an Agent Skills `name` (lowercase letters, digits and hyphens, matching its folder) [V] (https://agentskills.io/specification), a Claude Code plugin name (not starting with `claude-` or `anthropic-`) [V] (https://code.claude.com/docs/en/plugins-reference), and an MCP Registry server name.

The name check on 18 December 2026 ([launch-and-community.md](../research/launch-and-community.md#name-check)) found `peekpx` free on PyPI and npm, with no GitHub repository using it [V]. Several other candidates were taken on npm, crowded on GitHub, or used by a tool for the same audience [V].

## Decision

Use `peekpx` for the PyPI package, the command, the import package, the skill name, the plugin name and the MCP server name (`io.github.Lourdhu02/peekpx`). Keep the repository name `image-tools-for-coding-agents`, which describes the project in search results.

`pxscope` is the fallback, also free on PyPI and npm [V].

## Consequences

- One name everywhere: `uvx peekpx`, `peekpx diff`, skill `peekpx`.
- Short to type in agent commands; "peek" says look, "px" says pixels.
- The name must be registered on PyPI by the first release candidate; until then it can be taken. Registering is a manual step for the maintainer.
- Specs and folder names use `peekpx` now; a change of name before v0.1 means a search-and-replace across `docs/specs/`, `src/` and `skill/`.

## Alternatives considered

- `imgpeek`: an existing repository shows images inside Claude Code, the same audience [V].
- `pixel-loupe`: an active 114-star project of the same name [V].
- `agentloupe`, `squint-cli`: taken on npm [V].
- `pixelpeek`, `agent-zoom`: crowded or generic on GitHub [V].
- Using the repository name as the package name: too long for a command agents type often [I].

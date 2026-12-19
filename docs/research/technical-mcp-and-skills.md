# MCP, skills and plugin packaging

Checked on 18 December 2026. Marks are explained in [README.md](README.md#evidence-marks).

## MCP specification

| Item | Finding | Source | Mark |
|---|---|---|---|
| Current revision | 2026-07-28. Requests declare the protocol version in `_meta`; revisions 2025-11-25 and earlier are handled for backward compatibility | https://modelcontextprotocol.io/specification/versioning | [V] |
| Image content | `type: "image"`, base64 `data`, `mimeType`, optional `annotations` | https://modelcontextprotocol.io/specification/latest/server/tools | [V] |
| Resource links | `type: "resource_link"` with `uri`, `name`, `description`, `mimeType`; may be absent from `resources/list` | same | [V] |
| Embedded resources | `type: "resource"` with `text` or `blob`; servers using them should declare the `resources` capability | same | [V] |
| Structured output | `structuredContent` holds any JSON value. With an `outputSchema`, servers must conform and clients should validate. Tools should also return the same JSON as text | same | [V] |
| Schema dialect | JSON Schema 2020-12 by default | same | [V] |
| Errors | Tool execution errors use `isError: true` in the result | same | [V] |
| Tool names | Should be 1 to 128 characters from letters, digits, `_`, `.` and `-` | same | [V] |
| Size limits | None stated on the tools page | same | [V] |

## MCP client limits in Claude Code

Source: https://code.claude.com/docs/en/mcp, read in full [V].

| Item | Value | Mark |
|---|---|---|
| Warning threshold | Output over 10,000 tokens shows a warning | [V] |
| `MAX_MCP_OUTPUT_TOKENS` | Default 25,000; image results stay subject to it | [V] |
| Long text results | Over 50,000 characters, saved to a file; a tool can raise its own threshold up to 500,000 through `_meta["anthropic/maxResultSizeChars"]` | [V] |
| HTTP responses | Over 16 MiB fail | [V] |
| Original images | Since v2.1.283, original bytes of image results are kept on disk and their path is given to the model | [V] |

## MCP Python SDK

- Package `mcp` on PyPI, version 2.3.0 of 2 October 2026, MIT, Python 3.10 or later [V] (https://pypi.org/project/mcp/).
- The 2.x README shows a new server class and does not mention the 1.x `FastMCP` helper or an image helper [V]. Check the API before writing the server; do not copy 1.x examples [I].

## MCP Registry

- Still a preview, with the v0.1 API frozen since 24 October 2025 [V] (https://github.com/modelcontextprotocol/registry).
- Servers are published with the `mcp-publisher` CLI, not by pull request [V].
- The `io.github.<user>` namespace is proved by GitHub login or GitHub Actions [V].
- For a PyPI package, the README must contain `mcp-name: io.github.<user>/<server>`; an HTML comment is allowed [V] (https://github.com/modelcontextprotocol/registry, `docs/modelcontextprotocol-io/package-types.mdx`).

## Agent Skills format

Source: https://agentskills.io/specification, read in full [V]. The format was first developed by Anthropic and released as an open standard [V].

| Item | Rule | Mark |
|---|---|---|
| Layout | `<skill-name>/SKILL.md` required; optional `scripts/`, `references/`, `assets/` | [V] |
| `name` | Required. 1 to 64 characters, lowercase letters, digits and hyphens; no leading, trailing or double hyphen; must match the folder name | [V] |
| `description` | Required. 1 to 1,024 characters; says what the skill does and when to use it | [V] |
| Optional fields | `license`, `compatibility` (up to 500 characters), `metadata` (string map), `allowed-tools` (experimental) | [V] |
| Size | Metadata about 100 tokens; body under 5,000 tokens recommended; `SKILL.md` under 500 lines; references one level deep | [V] |
| Validator | `skills-ref validate` from https://github.com/agentskills/agentskills | [V] |
| Anthropic extra rules | `name` must not contain XML tags or the words "anthropic" or "claude"; `description` must not contain XML tags | [V] (https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) |

## Who reads SKILL.md, and where

| Host | Skill locations | Source | Mark |
|---|---|---|---|
| Claude Code | `~/.claude/skills`, `.claude/skills` (searched up to the repository root), plugin `skills/`. Extra frontmatter such as `when_to_use`, `allowed-tools`, `disable-model-invocation`. Description plus `when_to_use` truncated at 1,536 characters in the listing. `.agents/skills` support not confirmed | https://code.claude.com/docs/en/skills | [V] |
| Codex | `.agents/skills` from the working folder up to the repository root, `~/.agents/skills`, `/etc/codex/skills`. Optional `agents/openai.yaml` | https://learn.chatgpt.com/docs/build-skills | [V] |
| Gemini CLI | `.gemini/skills`, `~/.gemini/skills`, and `.agents/skills` aliases that win at the same level | https://geminicli.com/docs/cli/skills/ | [V] |
| VS Code with Copilot | `.github/skills`, `~/.copilot/skills`; reads `.claude/skills` and `.agents/skills` in the matching harness | https://code.visualstudio.com/docs/agents/reference/agent-skills-reference | [V] |
| OpenCode | `.opencode/skills`, `~/.config/opencode/skills`, `.claude/skills`, `.agents/skills` | https://opencode.ai/docs/skills.md | [V] |
| Cursor (Grok Build) | `.agents/skills`, `.cursor/skills`, and Claude and Codex folders; a forum report says the CLI missed `.agents/skills` | https://cursor.com/docs/skills (redirects) | [S] |

## Plugin packaging

| Host | Format | Source | Mark |
|---|---|---|---|
| Claude Code plugin | `.claude-plugin/plugin.json` is optional and needs only `name` (kebab-case). Components sit at the plugin root: `skills/<name>/SKILL.md`, `commands/`, `agents/`, `hooks/hooks.json`, `.mcp.json`, `bin/`. Names starting `claude-` or `anthropic-` are errors. Check with `claude plugin validate` | https://code.claude.com/docs/en/plugins-reference | [V] |
| Claude Code marketplace | `.claude-plugin/marketplace.json` with `name`, `owner`, `plugins[]`; each plugin needs `name` and `source` (relative path, GitHub, git subfolder, URL and others). Users run `claude plugin marketplace add owner/repo`, then `claude plugin install <plugin>@<marketplace>` | https://code.claude.com/docs/en/plugin-marketplaces | [V] |
| Codex plugin | New plugins should use a root `plugin.json` (Agent Plugins format) with `mcp.json`, `skills/` and `assets/`. `.codex-plugin/plugin.json` is a compatibility fallback. Codex sets `CLAUDE_PLUGIN_ROOT` for compatibility | https://developers.openai.com/codex/plugins/build/ | [V] |
| Codex marketplace | `.agents/plugins/marketplace.json` in the repository or home folder; legacy `.claude-plugin/marketplace.json` is also read. `codex plugin marketplace add owner/repo` | same | [V] |
| Agent Plugins standard | Vendor-neutral layout: `plugin.json`, `skills/`, `mcp.json`, `hooks.json`. Steering committee from Amazon, Cursor, Microsoft, OpenAI and Vercel | https://agent-plugins.org | [V] |

## What this means for the design

- One skill folder named after the package, passing the strictest rules: the Agent Skills spec plus Anthropic's reserved words [I].
- One plugin folder holding `skills/<name>/SKILL.md`, a `.claude-plugin/plugin.json` and a root `plugin.json`, so Claude Code and Codex read the same folder [I].
- Marketplace files at the repository root for both hosts: `.claude-plugin/marketplace.json` and `.agents/plugins/marketplace.json` [I]. Codex also reads the first [V].
- Document a manual install by copying the skill folder to `.agents/skills/` or `.claude/skills/`, which covers Codex, Gemini CLI, Copilot and OpenCode [I].
- MCP tools return the result JSON as `structuredContent` with an `outputSchema`, plus the same JSON as text, and point to written images with `resource_link`. Inline image content stays optional and small, because Claude Code counts images against `MAX_MCP_OUTPUT_TOKENS` [I].
- The skill and plugin layout is specified in [../specs/skill-and-mcp.md](../specs/skill-and-mcp.md).

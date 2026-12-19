# skill

**Status: Planned.** No skill file yet. This folder will be the plugin root for the agent skill. Implements [skill-and-mcp.md](../docs/specs/skill-and-mcp.md).

## Planned layout

| Path | Content | Added |
|---|---|---|
| `skills/peekpx/SKILL.md` | The skill: frontmatter and instructions | With the first release candidate |
| `skills/peekpx/references/commands.md` | Options and result fields per command | Same |
| `skills/peekpx/references/json.md` | Envelope, error codes, coordinates | Same |
| `.claude-plugin/plugin.json` | Claude Code plugin manifest | Same |
| `plugin.json` | Agent Plugins manifest read by Codex | Same |

Marketplace files sit at the repository root, not here: `.claude-plugin/marketplace.json` and `.agents/plugins/marketplace.json`, both pointing to `./skill` ([spec](../docs/specs/skill-and-mcp.md#plugin-manifests)).

## Rules

- No image logic and no scripts. The skill tells the agent how to call the `peekpx` CLI and read its JSON ([ADR 0004](../docs/adr/0004-cli-first-with-thin-skill-and-mcp-layers.md)).
- `SKILL.md` must pass the Agent Skills rules: `name` equals the folder name, lowercase, no "claude" or "anthropic"; `description` under 1,024 characters; body under 500 lines ([research](../docs/research/technical-mcp-and-skills.md#agent-skills-format)).
- Only standard fields in the frontmatter, so one file works in every host.
- Every command and option named in the skill must exist in the CLI, and every CLI command must be in the skill; a test checks both ([INTEGRATIONS.md](../docs/INTEGRATIONS.md#keeping-them-in-sync)).
- The skill pins the package version it was written for.

## Naming rules

- The skill folder and `name` are `peekpx`, matching the package ([ADR 0009](../docs/adr/0009-package-and-command-name.md)).
- Reference files are lowercase with hyphens, one level below the skill folder.

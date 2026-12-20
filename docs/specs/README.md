# Specifications for v0.1

**Status: Draft.** The unreleased 0.1.0 code implements these specs; they stay Draft until they are agreed. These specs turn [PLAN.md](../../PLAN.md), the [CLI contract](../CLI-CONTRACT.md) and the [research](../research/README.md) into detail that tests can be written against. Comments are welcome in an issue or in the Ideas discussion category.

`peekpx` is the proposed package and command name ([ADR 0009](../adr/0009-package-and-command-name.md), Proposed). If the name changes, these files change with it.

## Files

| Spec | What it defines |
|---|---|
| [functional-spec.md](functional-spec.md) | Users, user stories, scope and non-goals for v0.1. |
| [json-output.md](json-output.md) | The JSON envelope, shared objects, error codes and schema files, in prose and tables. |
| [fit-profiles.md](fit-profiles.md) | Named model-size profiles used by `inspect`, `zoom` and `tile`. |
| [skill-and-mcp.md](skill-and-mcp.md) | The skill folder, plugin manifests, install paths and the optional MCP server surface. |

### Commands

| Command | Spec | Writes files |
|---|---|---|
| `inspect` | [commands/inspect.md](commands/inspect.md) | No |
| `zoom` | [commands/zoom.md](commands/zoom.md) | Yes |
| `tile` | [commands/tile.md](commands/tile.md) | Yes |
| `grid` | [commands/grid.md](commands/grid.md) | Yes |
| `diff` | [commands/diff.md](commands/diff.md) | Optional |
| `contact-sheet` | [commands/contact-sheet.md](commands/contact-sheet.md) | Yes |
| `annotate` | [commands/annotate.md](commands/annotate.md) | Yes |
| `blur` | [commands/blur.md](commands/blur.md) | Yes |
| `convert` | [commands/convert.md](commands/convert.md) | Yes |
| `doctor` | [commands/doctor.md](commands/doctor.md) | No |

`measure` is planned after v0.1 only and has no spec yet.

## How to read a command spec

Each command file has the same sections: purpose, synopsis, inputs, options, result fields, errors, limits and open questions. Options shared by all commands (`--force`, `--max-pixels`, `--no-orient`) are defined once in [json-output.md](json-output.md#shared-options). Synopsis lines are planned commands, not something you can run.

## Status rules

- **Draft:** open for change without notice.
- **Agreed:** settled in milestone 0; changes need an issue.
- **Implemented:** matches a release; changes follow [What counts as a breaking change](../CLI-CONTRACT.md#what-counts-as-a-breaking-change).

All files are Draft on 18 December 2026.

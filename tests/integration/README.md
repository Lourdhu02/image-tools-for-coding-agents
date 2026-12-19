# integration

**Status: Planned.** See [Integration tests](../../docs/TESTING.md#integration-tests).

## What goes here

- Every command run as a subprocess: exit code, exactly one JSON document on standard output, files written only where asked.
- One end-to-end test per user story in the [functional spec](../../docs/specs/functional-spec.md#user-stories).
- Skill sync: every CLI command and option appears in the skill references, and nothing else does ([INTEGRATIONS.md](../../docs/INTEGRATIONS.md#keeping-them-in-sync)).
- MCP sync, once the server exists: same JSON from the tool and the command on the same fixture.
- A check that no command opens a network connection ([ADR 0002](../../docs/adr/0002-local-only-processing.md)).

## Naming rules

`test_cli_<command>.py`, `test_story_<number>_<short-name>.py`, `test_skill_sync.py`, `test_mcp_sync.py`.

# 0003. JSON output is the public contract

- Status: Accepted
- Date: 2026-12-18

## Context

The first version checklist in [PLAN.md](../../PLAN.md) says every command returns JSON an agent can read. The main users are agents, which parse output rather than read it, and the skill file and MCP server will both pass the same JSON through. [RELEASES.md](../RELEASES.md#versioning) already names CLI commands and JSON output as part of the public contract.

## Decision

Each command prints one JSON document to standard output, success or failure, with a `schema_version` field. Field names, types, units, exit codes and coordinate conventions are versioned under Semantic Versioning as described in [CLI-CONTRACT.md](../CLI-CONTRACT.md). Human-readable text goes to standard error and is not part of the contract.

## Consequences

- Agents and scripts can rely on field names across releases.
- Every output change needs a snapshot test update and a decision on whether it is breaking, which slows small changes down.
- Field names need care before v0.1, when changing them is still cheap.
- A JSON Schema per command will be shipped and tested.

## Alternatives considered

- Human-readable text by default with a `--json` flag: agents would sometimes forget the flag and get output they parse badly.
- Unversioned JSON: agents would break silently on changes.

# snapshots

**Status: Planned.** See [JSON snapshot tests](../../docs/TESTING.md#json-snapshot-tests).

## What goes here

Stored JSON output for every command and every documented error code, and the tests that compare against them.

## Rules

- Compare parsed JSON, ignoring only `tool_version` and absolute paths of written files.
- Validate every snapshot against its schema in [src/peekpx/schemas/](../../src/peekpx/schemas/README.md).
- A changed snapshot is a contract change: the pull request says whether it is breaking under [CLI-CONTRACT.md](../../docs/CLI-CONTRACT.md#what-counts-as-a-breaking-change).

## Naming rules

`<command>/<case>.json`, for example `diff/two-buttons-changed.json`, `zoom/error-region-out-of-bounds.json`.

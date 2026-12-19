# schemas

**Status: Planned.** No schema files yet. Implements [json-output.md](../../../docs/specs/json-output.md#schema-files).

## What goes here

- One JSON Schema file per command, describing the whole envelope with that command's `result`.
- Shared definitions (image reference, region, output file, fit check, error, warning) in one common file referenced by the others.
- Written in JSON Schema 2020-12, the default dialect in the MCP specification [V] (https://modelcontextprotocol.io/specification/latest/server/tools).

## Rules

- Shipped inside the package so agents and the MCP server can read them.
- `schema_version` in output must equal the version in the schema file.
- Every snapshot test validates output against these files ([TESTING.md](../../../docs/TESTING.md#json-snapshot-tests)).
- Changing a required field, type or meaning is a breaking change ([CLI-CONTRACT.md](../../../docs/CLI-CONTRACT.md#what-counts-as-a-breaking-change)).

## Naming rules

`<command>.schema.json`, using the command name with its hyphen (`contact-sheet.schema.json`); shared definitions in `common.schema.json`.

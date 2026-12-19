# cli

**Status: Planned.** No code yet. Implements [CLI-CONTRACT.md](../../../docs/CLI-CONTRACT.md).

## What goes here

- The `peekpx` entry point and one subcommand per command.
- Parsing options into typed values, with shared options (`--force`, `--max-pixels`, `--no-orient`) defined once.
- Turning errors into the JSON error object and exit code ([json-output.md](../../../docs/specs/json-output.md#error-codes)).
- Printing exactly one JSON document to standard output; progress and warnings for people to standard error.
- Catching every unexpected exception as `internal_error` with exit code 70, never a traceback on standard output.

## Rules

- No image logic here; call `commands`.
- Argument parsing from the standard library unless an ADR says otherwise ([ADR 0007](../../../docs/adr/0007-dependency-policy.md)).
- Help text examples must be runnable and are tested.

## Naming rules

Modules: `main` (entry point), `options`, `output`.

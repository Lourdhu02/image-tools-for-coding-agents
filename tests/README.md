# tests

**Status: Planned.** No tests yet. The approach is in [docs/TESTING.md](../docs/TESTING.md).

| Folder | Kind of test |
|---|---|
| [unit/](unit/README.md) | Pure functions in `core`, `diff` and `tiling`, on tiny images built in the test. |
| [golden/](golden/README.md) | Commands that write images, compared with stored expected images. |
| [snapshots/](snapshots/README.md) | JSON output of every command, compared with stored snapshots and validated against the schemas. |
| [integration/](integration/README.md) | The CLI run as a subprocess; skill and MCP sync checks. |
| [hostile/](hostile/README.md) | Malformed, oversized and malicious inputs. |
| [fixtures/](fixtures/README.md) | Input images and the rules for adding them. |

## Naming rules

- Test files: `test_<module or command>.py`, mirroring the package layout.
- One behaviour per test, named for what it checks: `test_zoom_rejects_region_past_edge`.
- Expected files sit next to the tests that use them, named after the test.
- Run everything with `uv run pytest`.

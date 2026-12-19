# src

**Status: Planned.** No code yet. This folder will hold the Python package, using the `src` layout so tests run against the installed package, not the working tree.

| Folder | Content |
|---|---|
| [peekpx/](peekpx/README.md) | The package. Name proposed in [ADR 0009](../docs/adr/0009-package-and-command-name.md). |

The module map is in [docs/ARCHITECTURE.md](../docs/ARCHITECTURE.md#folder-and-module-map).

## Rules

- Nothing else goes in `src/`: no scripts, fixtures or notebooks.
- Packaging configuration (`pyproject.toml`) lives at the repository root and is added with the first code.

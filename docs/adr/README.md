# Architecture decision records

Decisions that are expensive to reverse are recorded here, one file per decision, as set out in [ADR 0001](0001-record-architecture-decisions.md) and [GOVERNANCE.md](../../GOVERNANCE.md#decision-model).

## Index

| ADR | Title | Status |
|---|---|---|
| [0001](0001-record-architecture-decisions.md) | Record architecture decisions | Accepted |
| [0002](0002-local-only-processing.md) | Local-only processing | Accepted |
| [0003](0003-json-output-is-the-public-contract.md) | JSON output is the public contract | Accepted |
| [0004](0004-cli-first-with-thin-skill-and-mcp-layers.md) | CLI first, with the skill and MCP server as thin layers | Accepted |
| [0005](0005-python-toolchain.md) | Python with uv, ruff, mypy and pytest | Accepted |
| [0006](0006-diff-method.md) | Diff by thresholded pixel difference grouped on a cell grid | Accepted |
| [0007](0007-dependency-policy.md) | Pillow is the only runtime dependency | Accepted |
| [0008](0008-distribution-pypi-only.md) | Distribute on PyPI only for v0.1 | Accepted |
| [0009](0009-package-and-command-name.md) | Name the package, command, skill and plugin `peekpx` | Accepted |

ADRs 0006 to 0009 come from the [research of 18 December 2026](../research/README.md).

## Writing one

1. Copy [0000-template.md](0000-template.md) to the next free number with a short kebab-case title.
2. Set the status to Proposed and open a pull request. Link the issue that prompted it.
3. Leave it open for comment for at least 7 days, unless it fixes a security problem.
4. On merge, set the status to Accepted or Rejected and add it to the index.

Accepted records are not rewritten. To change a decision, write a new record and set the old one to "Superseded by ADR NNNN".

## Statuses

- **Proposed:** under discussion.
- **Accepted:** in force.
- **Rejected:** considered and declined; kept for the reasoning.
- **Superseded:** replaced by a later record.

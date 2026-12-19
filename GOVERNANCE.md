# Governance

This is an independent project maintained through the personal GitHub account [@Lourdhu02](https://github.com/Lourdhu02). No employer or company controls its roadmap, releases or contributor access.

## Decision model

The project has a single maintainer, listed in [MAINTAINERS.md](MAINTAINERS.md), who sets scope, merges pull requests and publishes releases.

- Small decisions (a bug fix, a docs change) are made in the issue or pull request.
- Decisions that are expensive to reverse are recorded as architecture decision records in [docs/adr/](docs/adr/README.md). This includes JSON output fields, exit codes, coordinate conventions, dependencies, supported platforms and the shape of the skill file and MCP server.
- An ADR starts as Proposed and stays open for comment for at least 7 days before it is Accepted, unless it fixes a security problem.
- [PLAN.md](PLAN.md) is the starting point, not a promise. User evidence and maintenance cost can change priorities; when they do, ROADMAP.md is updated and the reason is given.
- The stop rule in PLAN.md is binding on the maintainer. If it triggers, feature work stops as described in [ROADMAP.md](ROADMAP.md#four-weeks-after-launch-stop-rule).

## Maintainer responsibilities

- Explain why an issue or pull request is closed.
- Respond within the targets in [docs/MAINTAINING.md](docs/MAINTAINING.md), or say when that is not possible.
- Review dependency, security and release risks before each release.
- Credit contributors in release notes.
- Enforce the [Code of Conduct](CODE_OF_CONDUCT.md).

## Becoming a maintainer

There is no fixed timetable, but the path is:

1. **Contributor:** merged pull requests, reviews or triage help.
2. **Triager:** after several useful contributions over about three months, the maintainer may offer the GitHub triage role. Triagers label, close duplicates and ask for information. They do not merge.
3. **Maintainer:** after sustained triage or review work, the maintainer may offer write access for named areas (for example `area/diff` or `area/skill`). Scope and permissions are added to MAINTAINERS.md before access is granted.

PyPI ownership and repository administration stay with @Lourdhu02 unless a change is recorded in an ADR and announced in a pinned discussion.

## Continuity

If the maintainer expects to be away for more than a month, a pinned discussion will say so and the README status line will be updated.

If there is no maintainer activity on issues, pull requests or releases for six months, users should assume the project is unmaintained. Because the code is MIT-licensed, anyone may fork it. The maintainer intends to do one of the following before stepping away for good:

- hand repository and PyPI ownership to an existing maintainer or triager who agrees to take it, and record that in MAINTAINERS.md; or
- archive the repository as described below.

## Archiving

Before archiving, the maintainer will:

1. Publish a final release or a pinned notice stating the last supported version and any known security issues.
2. Update the README status line to say the project is archived and link any active fork the maintainer is aware of.
3. Close open issues and pull requests with a short explanation.
4. Archive the GitHub repository. Published PyPI releases stay available; no release is deleted.

An archived project is never described as maintained.

## Changes to this document

Changes to governance are made by pull request, recorded as an ADR, and left open for comment for at least 14 days.

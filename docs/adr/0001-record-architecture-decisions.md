# 0001. Record architecture decisions

- Status: Accepted
- Date: 2026-12-18

## Context

The project has one maintainer and hopes to attract contributors. Choices about JSON fields, coordinates, dependencies and integrations will be questioned later by people who were not there when they were made. Agents and scripts will depend on some of those choices, so they need a stable written reason.

## Decision

Record decisions that are expensive to reverse as short Markdown files in `docs/adr/`, numbered in order, using [0000-template.md](0000-template.md). The process is in [README.md](README.md).

## Consequences

- Contributors can see why something is the way it is before proposing a change.
- A change to an accepted decision needs a new record, which slows down churn on the public contract.
- Small decisions stay in issues and pull requests; not everything needs a record.

## Alternatives considered

- Decisions only in issues: hard to find later and mixed with unrelated discussion.
- A single design document: edits overwrite the history of why something changed.

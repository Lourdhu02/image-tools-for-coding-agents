# 0002. Local-only processing

- Status: Accepted
- Date: 2026-12-18

## Context

[PLAN.md](../../PLAN.md) describes a local command-line tool, and its packaging recipe starts with "One ability, local, no API keys". In RESEARCH.md, the most-starred comparable skill describes itself as "no cloud, no API keys" [V]. Users will point this tool at screenshots that may contain private data.

## Decision

All image processing runs on the user's machine. The tool makes no network calls, needs no account or API key, and collects no telemetry. Commands that run models (OCR, captioning) are out of scope; the agent's own model reads the pixels the tool prepares.

## Consequences

- No privacy question about where images go, which makes the tool easier to adopt at work.
- Works offline and in sandboxed agent environments.
- Some features are ruled out, such as hosted visual comparison or OCR. These are listed as out of scope in [ROADMAP.md](../../ROADMAP.md#out-of-scope).
- A test should confirm that no command opens a network connection.

## Alternatives considered

- Optional cloud features: add keys, accounts and a privacy policy for little gain over what the agent's own model already does.

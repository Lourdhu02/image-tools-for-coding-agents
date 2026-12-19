# Research

Checked on 18 December 2026. This folder holds the evidence behind [PLAN.md](../../PLAN.md), the [specs](../specs/README.md) and the [architecture decisions](../adr/README.md). [RESEARCH.md](../../RESEARCH.md) at the root is a one-page summary of it.

## Files

| File | What it covers |
|---|---|
| [claims-check.md](claims-check.md) | Every claim in PLAN.md and the first research notes, rechecked: confirmed, corrected or could not verify. |
| [competitors.md](competitors.md) | Image MCP servers, image skills, visual-regression tools and agent-side zoom features, and whether the gap still holds. |
| [technical-agent-image-limits.md](technical-agent-image-limits.md) | How model APIs and coding agents resize or limit images, and the evidence that cropping helps. |
| [technical-mcp-and-skills.md](technical-mcp-and-skills.md) | MCP content types and client limits, the Agent Skills format, and plugin packaging for Claude Code, Codex and others. |
| [technical-diff-methods.md](technical-diff-methods.md) | Image-diff libraries and methods, with licences and dependency weight. |
| [technical-image-safety.md](technical-image-safety.md) | Pillow limits, decoder vulnerabilities, EXIF orientation and very large images. |
| [technical-distribution.md](technical-distribution.md) | PyPI with uv and pipx, standalone builds, signing and trusted publishing. |
| [launch-and-community.md](launch-and-community.md) | Where coding-agent users gather, directory submission rules, how comparable skills launched, and the name check. |

## Method

- Official documentation first: model API docs, agent docs, the MCP specification, the Agent Skills specification, Pillow and PyPI docs.
- GitHub repository data (stars, licence, creation date, last push, commit and contributor counts) from the public GitHub API on 18 December 2026.
- Package names checked against the PyPI JSON API and simple index, the npm registry and GitHub repository search.
- Where a site refused automated reading (Reddit, npm package pages, some PyPI pages), the finding comes from a search summary and is marked `[S]`.
- Long pages were read as extracted text. Where only part of a page was read, the file says so.

## Evidence marks

| Mark | Meaning |
|---|---|
| `[V]` | The page was opened and read, or the value came straight from the GitHub or PyPI API. |
| `[S]` | Seen only in a search result summary. Treat as a lead, not a fact. |
| `[W]` | Weak source: vendor blog, news aggregator, third-party mirror or forum post. |
| `[I]` | Inference from the sources, not stated by any of them. |

Every factual line carries a mark, and every `[V]`, `[S]` or `[W]` line carries a URL. Star counts are dated because they change daily.

## Known limits of this research

- GitHub search hit its rate limit partway through the competitor sweep. Five keyword searches were covered by web search instead, so very small repositories may be missing [V].
- The GitHub stargazer-history endpoint returned 404 and the OSSInsight API reports it was shut down, so "stars in the last month" figures cannot be rechecked [V] (https://api.ossinsight.io).
- Star counts cannot show whether stars are organic.
- Reddit blocked automated reading, so community sizes and rules are `[W]` or `[S]` only.
- Model limits change often. Recheck [technical-agent-image-limits.md](technical-agent-image-limits.md) before each release that changes a fit profile.

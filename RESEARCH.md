# Image Tools for Coding Agents: research summary

First collected 16 December 2026; rechecked in full on 18 December 2026. The evidence, sources and method are in [docs/research/](docs/research/README.md). Marks: `[V]` page opened and read, `[S]` search summary only, `[W]` weak source, `[I]` inference.

## The problem is real and still open

- Model APIs resize large images: 1,568 px long edge on the Anthropic standard tier, 2,576 px on its high tier, 2,048 px for OpenAI high detail, 768 px tiles on Gemini [V]. Details: [technical-agent-image-limits.md](docs/research/technical-agent-image-limits.md).
- Coding agents resize again: Claude Code "resizes and recompresses large images", OpenCode caps at 2,000 px by default [V].
- The vendors' advice for small detail is to crop and send the crop [V]. Claude Code's docs suggest doing it with ImageMagick [V].
- The computer-use zoom bug (12 px text lost to a 3.3x downsample) is anthropics/claude-code issue 82437, closed as stale, not fixed [V].
- DiffSpot: the best of 13 models found 40.7% of true changes between web-interface pairs [V].

## The pattern works, with corrections

- claude-video 23,859 stars, ffmpeg-skill 17,569, geo-sleuth 8,714, all MIT [V].
- ffmpeg-skill is maintainer-led, not single-author: 29 contributors [V]. Only claude-video is single-author [V].
- Commit counts range from 33 to 1,164, not "100 to 1,100" [V].
- Base rates grew: 89 of 41,218 `agent-skills` repositories created since 1 September have over 1,000 stars [V].
- Full table: [claims-check.md](docs/research/claims-check.md).

## The gap holds, but is narrower

- Two projects with about 1.3k stars give agents local crop and region-ranked pixel diff: Anionex/agent-vision-toolkit (1,270) and ysr666/dsh-vision-router (1,324) [V]. Both serve text-only models through a vision API; one sends data off the machine by default [V].
- The ffmpeg-skill author has an imagemagick-skill (4 stars) with crop, montage and SSIM compare [V].
- Single-feature tools closest to the plan have 3 to 27 stars and are mostly dormant [V].
- No project found combines keyless local operation, native-resolution zoom of files, host-sized tiles, a coordinate grid and region JSON from diff behind one CLI, skill and MCP server [I].
- Full survey: [competitors.md](docs/research/competitors.md).

## Technical choices the research supports

- Diff: thresholded Pillow difference grouped on a cell grid; no library returns separate regions without scipy or OpenCV [V]. [ADR 0006](docs/adr/0006-diff-method.md).
- Dependencies: Pillow 13.0 or later only; numpy 2.5 and scipy 1.18 drop Python 3.11 [V]. [ADR 0007](docs/adr/0007-dependency-policy.md).
- Safety: Pillow's default limit is 89,478,485 pixels; 900-megapixel images need an explicit limit and about 3.6 GB [V][I]. [technical-image-safety.md](docs/research/technical-image-safety.md).
- Distribution: PyPI with `uvx` and `uv tool install`; standalone executables bring signing and antivirus costs [V][S]. [ADR 0008](docs/adr/0008-distribution-pypi-only.md).
- Packaging: Agent Skills format; Codex prefers a root `plugin.json`, with `.codex-plugin` as a fallback [V]. [technical-mcp-and-skills.md](docs/research/technical-mcp-and-skills.md).
- Name: `peekpx` is free on PyPI, npm and GitHub [V]. [ADR 0009](docs/adr/0009-package-and-command-name.md).

## Launch

- Comparable skills grew through skill directories and newsletters, not Hacker News; claude-video's Show HN got 1 point [V].
- Key directory rules: awesome-claude-code needs 14 days of activity or 100 stars; travisvn/awesome-claude-skills closes entries under 10 stars; the MCP Registry needs an `mcp-name` line in a PyPI README [V].
- Details and a launch sequence: [launch-and-community.md](docs/research/launch-and-community.md).

## Money

- ffmpeg-skill has a Sponsor button; ccusage (19,941 stars, MIT) shows sponsor tiers [V].

## Could not verify

- Whether any star count is organic, and "stars in the last month": star history is no longer available [V].
- Claude Code's exact image resize threshold; it is not documented [V].
- Whether Codex's original-resolution `view_image` is on by default [V].
- Subreddit sizes and rules: Reddit refused automated reading [W].
- The eight repositories behind PLAN.md's packaging recipe are not named.

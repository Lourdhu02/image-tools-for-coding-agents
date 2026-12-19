# Launch and community

Checked on 18 December 2026. Marks are explained in [README.md](README.md#evidence-marks). Stars are from the GitHub API on that date.

## Where coding-agent users gather

Reddit refused automated reading, so sizes and rules below are weak. Read each sidebar by hand before posting.

| Place | What was found | Source | Mark |
|---|---|---|---|
| r/ClaudeAI | About 1.3 million members; the sidebar reportedly asks showcase posts to teach rather than advertise | https://thedecipherist.com/articles/claudeai_banned_on_reddit/ | [W] |
| r/ClaudeCode | A third-party launch guide advises against launch-style posts there | https://cdn.jsdelivr.net/gh/narailabs/doc-wiki@main/launch/reddit-claudecode.md | [W] |
| r/LocalLLaMA | Figures from 522k to 733k members; reportedly added karma minimums and tighter self-promotion rules | https://tokenfeed.pages.dev/rlocalllama-deploys-automod-to-fight-the-slop-it-helped-create | [W] |
| Cursor forum | Its FAQ has a section limiting self-promotion | https://forum.cursor.com/faq | [S] |
| r/cursor, r/mcp, r/codex, r/OpenAI, official Discords, OpenAI developer forum | Not checked | - | - |

## Directories and their submission rules

| Directory | Stars | How to submit | Rules that matter | Source | Mark |
|---|---|---|---|---|---|
| Official MCP Registry | - | `mcp-publisher` CLI | Preview. PyPI packages need `mcp-name: io.github.<user>/<server>` in the README. Several directories reportedly pull from it | https://github.com/modelcontextprotocol/registry | [V], [S] for the pulling |
| anthropics/skills | 209,209 | None visible | Examples of Anthropic's own skills; no community path found | https://github.com/anthropics/skills | [V] |
| anthropics/claude-plugins-official | 50,133 | Form at claude.ai/directory/manage | The repository hosts only Anthropic's own plugins; pull requests are not monitored | https://github.com/anthropics/claude-plugins-official | [V] |
| punkpeye/awesome-mcp-servers | 99,328 | Pull request | Alphabetical within a category; the pull request must link to the server's Glama listing; public, self-installable servers only | https://github.com/punkpeye/awesome-mcp-servers | [V] |
| hesreallyhim/awesome-claude-code | 60,265 | Issue form in the web UI only | The resource must be at least 14 days old with continued commits, or have at least 100 stars. One recommendation at a time | https://github.com/hesreallyhim/awesome-claude-code | [V] |
| ComposioHQ/awesome-claude-skills | 81,834 | Pull request | Must come from real use and include examples | https://github.com/ComposioHQ/awesome-claude-skills | [V] |
| travisvn/awesome-claude-skills | 16,131 | Pull request | Under 10 stars is closed automatically; needs social proof; last push April 2026 | https://github.com/travisvn/awesome-claude-skills | [V] |
| VoltAgent/claude-code-skills | 38,198 | Pull request | Brand-new skills are not accepted; needs real community use | https://github.com/VoltAgent/claude-code-skills | [V] |
| skillmatic-ai/awesome-agent-skills | 706 | Pull request | - | https://github.com/skillmatic-ai/awesome-agent-skills | [V] |
| Glama | - | Indexed from GitHub; claim by GitHub sign-in | Optional `/.well-known/glama.json` | https://glama.ai/mcp/servers | [S] |
| mcp.so | - | Submit button or GitHub issue | - | https://mcp.so | [S] |
| PulseMCP | - | Reportedly not taking new servers directly; points to the official registry | - | https://www.pulsemcp.com | [S] |
| Smithery | - | CLI or dashboard | Hosted proxy reportedly ended 31 October 2026; continues as a directory | https://smithery.ai | [S] |
| SkillsMP, skills.sh, tessl.io | - | Crawl GitHub for `SKILL.md` | claude-video is listed on skills.sh and tessl.io | https://skills.sh | [S] |

## How the comparable skills launched

| Project | What happened | Source | Mark |
|---|---|---|---|
| claude-video | A Show HN post on 27 July 2026 got 1 point and no comments. Growth came from write-ups and skill directories. The README opens with an install table per app and no GIF | https://news.ycombinator.com/item?id=49070557, https://github.com/bradautomates/claude-video | [V] for HN and README, [S] for write-ups |
| ffmpeg-skill | No Hacker News submission found. Covered by a newsletter. The README has a logo, a one-line promise, "no cloud, no API keys, standard library", CI and OpenSSF Scorecard badges, an npm installer, a Japanese README, SECURITY and PRIVACY files, agent eval results and MCP registry files | https://hn.algolia.com, https://alphasignal.ai/news/ffmpeg-skill-gives-ai-coding-agents-a-verifiable-video-workflow-with-42-tools.md, https://github.com/kajisho5/ffmpeg-skill | [V] for README and HN search, [S] for coverage |
| geo-sleuth | Newsletter coverage and an announcement on X. README: centred title, hero GIF, one dramatic measured caption, English, Chinese and Japanese READMEs, "works with" badges for six agents, worked cases with numbers | https://alphasignal.ai/repo/geo-sleuth-turns-any-coding-agent-into-an-open-source-photo-detective, https://github.com/Oldcircle/geo-sleuth | [S] for coverage, [V] for README |

Pattern [I]: one measured claim and a demo at the top, a one-line install for several agents, listings in skill and MCP directories, and newsletter coverage. Hacker News was not where these grew.

## Proposed launch sequence

All [I].

1. Two weeks before launch: tag a release candidate, publish to PyPI, publish to the MCP Registry (needs the `mcp-name` line), and let Glama index the repository.
2. Launch day: README with a measured hero result (for example, a diff that lists the one changed button a model missed), a short demo, and install lines for Claude Code, Codex and a manual `.agents/skills` copy.
3. Launch day: one post in r/ClaudeAI written as a worked example, plus the Anthropic plugin directory form and the awesome-mcp-servers pull request with the Glama link.
4. Day 14 or later, with commits in between: awesome-claude-code issue form. After 10 stars: travisvn/awesome-claude-skills.
5. Do not post to r/ClaudeCode or r/LocalLLaMA as a launch; answer threads about blurry screenshots instead.

## Name check

PyPI JSON API and simple index return 404 when a name is free (https://pypi.org/pypi/NAME/json). GitHub repository search by name (https://api.github.com/search/repositories). npm registry for a possible `npx` installer (https://registry.npmjs.org/NAME).

| Name | PyPI | npm | GitHub | Verdict | Mark |
|---|---|---|---|---|---|
| `peekpx` | Free (JSON API 404, simple index 404) | Free (404) | No repositories | Proposed | [V] https://pypi.org/pypi/peekpx/json, https://registry.npmjs.org/peekpx |
| `pxscope` | Free | Free | shigma/pxscope, 4 stars, an unrelated 2018 project | Fallback | [V] https://pypi.org/pypi/pxscope/json, https://github.com/shigma/pxscope |
| `lookclose` | Free | - | Only "lookcloser" variants, 1 star or fewer | Possible | [V] |
| `pxlens` | Free | - | A test organisation with no stars | Possible | [V] |
| `peekpixel` | Free | - | One repository, no stars | Possible | [V] |
| `loupe-cli` | Free | - | louper-cli, 5 stars | Possible | [V] |
| `pixelpeek` | Free | - | 33 repositories, top 3 stars | Crowded | [V] |
| `agent-zoom` | Free | - | About 100 loose matches | Generic | [V] |
| `zoomlens` | Free | - | zoomlens.js, 8 stars | JavaScript clash | [V] |
| `agentloupe` | Free | Taken | Three repositories, no stars | Avoid | [V] |
| `squint-cli` | Free | Taken | None | Avoid | [V] |
| `imgpeek` | Free | - | danielyj147/imgpeek shows images inside Claude Code | Avoid: same audience | [V] https://github.com/danielyj147/imgpeek |
| `pixel-loupe` | Free | - | twlatl/PixelLoupe, 114 stars, active | Avoid | [V] https://github.com/twlatl/PixelLoupe |

Note: the PyPI project page itself returned a browser challenge to automated requests, so the JSON API and simple index were used instead [V]. Code search for "peekpx" finds only unrelated identifiers inside other projects [V]. Nothing is registered yet; reserving the name is a manual step for the maintainer. See [ADR 0009](../adr/0009-package-and-command-name.md).

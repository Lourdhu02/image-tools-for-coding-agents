# Security policy

## Supported versions

No version has been released.

| Version | Security fixes |
|---|---|
| None released | Not applicable |

From the first release, only the latest `0.x` minor version receives security fixes. Users of older versions will be asked to upgrade. The policy after `1.0.0` will be set in [docs/RELEASES.md](docs/RELEASES.md#support-window) before that release.

## Reporting a vulnerability

Report privately through [GitHub private vulnerability reporting](https://github.com/Lourdhu02/image-tools-for-coding-agents/security/advisories/new). If that form is not available, email [b.lourdhuraju1234@gmail.com](mailto:b.lourdhuraju1234@gmail.com) with "security" in the subject.

Do not open a public issue, discussion or pull request for a vulnerability.

Please include:

- the version or commit, operating system and Python version;
- the command or MCP tool call that triggers the problem;
- a minimal input that reproduces it. A crafted or synthetic file is best. Never send private screenshots;
- what an attacker gains.

## What to expect

These are targets from a single volunteer maintainer, not guarantees:

| Step | Target |
|---|---|
| Acknowledge the report | 5 days |
| Confirm or reject, with an initial severity | 14 days |
| Fix released and advisory published | 90 days from the report, sooner when possible |

Fixes are developed in a private GitHub security advisory and released as a new patch version. The advisory credits the reporter unless they ask not to be named. A CVE is requested through GitHub when the issue affects a published release.

## Threat model

The tool reads image files that may come from anywhere, writes files, and may be driven by an agent whose instructions can be influenced by the content it reads. These are the areas where reports are most useful. The mitigations below are in the unreleased 0.1.0 code, except those for the MCP server, which does not exist yet.

### Decoding untrusted images

Facts below were checked on 18 December 2026 ([technical-image-safety.md](docs/research/technical-image-safety.md)).

- **Decompression bombs.** A small file can decode to a huge pixel buffer and exhaust memory. Pillow's `Image.MAX_IMAGE_PIXELS` defaults to 89,478,485 pixels; Pillow warns above it and raises an error above twice it [V] (https://pillow.readthedocs.io/en/stable/reference/Image.html). The tool will treat the warning as an error, check every frame rather than only the first, and expose `--max-pixels` with a fixed ceiling instead of turning the limit off. A 2026 advisory describes multi-frame files bypassing the first-frame check [S] (https://advisories.gitlab.com/pypi/pillow/CVE-2026-96636/).
- **Memory.** Very large images are a real use case. A 900-megapixel RGB image needs about 3.6 GB decoded [I], and Pillow's crop is not lazy [V], so commands will estimate memory before decoding and fail with a JSON error rather than run the machine out of memory.
- **Malformed files.** Image decoders, including the C libraries behind Pillow, have a history of memory-safety bugs. Pillow 13.0.0 fixed about 35 issues, including a JPEG decoder overflow, a bundled OpenJPEG heap overflow and several bomb-check bypasses [V] (https://pillow.readthedocs.io/en/stable/releasenotes/13.0.0.html). The tool will:
  - require Pillow 13.0 or later and raise the floor when a fix affects an accepted format ([ADR 0007](docs/adr/0007-dependency-policy.md));
  - accept only PNG, JPEG, WebP, GIF, TIFF, BMP and, where the build supports it, AVIF, refusing formats such as JPEG 2000, EPS and DDS that carried recent advisories;
  - refuse truncated files instead of setting `LOAD_TRUNCATED_IMAGES`;
  - report decode failures as a JSON error with a non-zero exit code rather than a traceback.
- Bugs in Pillow itself should also be reported to Pillow.

### Output paths

- Commands that write files (`zoom`, `tile`, `grid`, `contact-sheet`, `annotate`, `blur`, `convert`) write only to the path or directory given.
- Existing files are not overwritten without an explicit option.
- Generated file names (for example tile names) are built from indices, never from metadata or other content inside the input file.
- Paths are resolved before writing; a generated name that would escape the output directory is an error.

### The MCP server

The optional MCP server is planned to run over stdio only, started by the agent's host, with no network listener. It will expose the same operations as the CLI and nothing else: no shell commands, no arbitrary file reads. File access will be limited to the client's roots or directories the user configures, and a path outside them is refused. Written images are returned as links to files; inline images are returned only on request, because hosts count them against output limits (25,000 tokens by default in Claude Code [V], https://code.claude.com/docs/en/mcp). Text the server returns from image metadata is data, and the skill file will say so, because metadata can carry prompt-injection text aimed at the agent.

### Metadata and private screenshots

- Images can carry GPS coordinates, device serial numbers, author names and embedded thumbnails. `inspect` reports metadata on purpose, in summary form by default. Other commands will strip metadata from the images they write unless asked to keep it.
- Text from metadata and PNG text chunks is cut to 1,000 characters and returned with a `metadata_untrusted` warning ([json-output.md](docs/specs/json-output.md#number-and-text-rules)). Pillow itself caps PNG text chunks at 1 MB each [V] (https://pillow.readthedocs.io/en/stable/handbook/image-file-formats.html).
- `blur` defaults to a solid fill, because blurred or pixelated text can sometimes be recovered [I].
- Screenshots often contain tokens, email addresses or customer data. Do not attach real screenshots to issues or test fixtures. Test fixtures must be synthetic or openly licensed.

## Out of scope

- Behaviour of the coding agent or its host application.
- Vulnerabilities in dependencies with no impact on this project; report those to the dependency.
- Denial of service from images the user explicitly allowed past the pixel limit.

Release artifacts will carry build provenance attestations; see [docs/RELEASES.md](docs/RELEASES.md#verifying-a-release).

# Changelog

All notable changes to this project are recorded in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html). Changes to JSON output are listed under their own heading because agents depend on it. See [docs/RELEASES.md](docs/RELEASES.md) for the release process.

## [Unreleased]

No package has been published.

### Added

- The `peekpx` command-line tool with ten commands: `inspect`, `zoom`, `tile`, `grid`, `diff`, `contact-sheet`, `annotate`, `blur`, `convert` and `doctor`.
- Image loading with an accepted-format list, a pixel limit checked on every frame before decoding, a memory estimate before decoding, refusal of truncated files and EXIF orientation.
- Fit profiles for six vendor tiers, used by `inspect`, `zoom`, `tile`, `contact-sheet` and `convert`.
- A JSON Schema file for every command, shipped in the package.
- The skill file, its command and JSON references, and two plugin manifests in `skill/`.
- Tests on generated images: unit, golden, snapshot, integration and hostile input tests.

### JSON output

- Schema version 1: the envelope, shared objects, error codes and warning objects as described in [docs/specs/json-output.md](docs/specs/json-output.md).

### Known limits

- Not yet tested with real screenshots.
- The marketplace files, the MCP server and `measure` are not included.

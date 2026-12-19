# Releases and support

This is the release policy for future software. No version has been published yet, and the automation described here exists as a workflow but has never run.

## Versioning

Use [Semantic Versioning](https://semver.org/spec/v2.0.0.html) for the package, CLI, skill file and MCP server, which share one version. Before `1.0.0`, incompatible changes may occur in a new minor version and will be called out in release notes. After `1.0.0`, incompatible public behaviour requires a major version unless a documented deprecation path applies.

The public contract is everything in [CLI-CONTRACT.md](CLI-CONTRACT.md): commands, options, JSON output, exit codes and coordinate conventions. It also covers the commands the skill file and MCP server expose. Define and test these contracts before the first release.

Tags are `vX.Y.Z`. Release candidates are tagged `vX.Y.Z-rc.N`; the matching Python package version is written `X.Y.ZrcN`, which is how PEP 440 normalises it. The tag and the version in `pyproject.toml` must refer to the same release.

## Release candidates

Publish a release candidate to PyPI before any release that changes JSON output, exit codes, supported platforms or the skill file, and before every `0.x.0` and `x.0.0` release. Install the candidate on all three operating systems and run the checks in step 6 below. Leave it for at least 3 days before the final release unless it fixes a security problem.

## Release checklist

1. **Scope.** All issues in the GitHub milestone are closed or moved. No open `security` issue affects the release.
2. **Dependencies.** Review merged Dependabot updates and `uv.lock` changes since the last release. Check Pillow, if used, is on a version with current security fixes.
3. **Changelog.** Move entries from `Unreleased` in [CHANGELOG.md](../CHANGELOG.md) to a new version heading with the date. List JSON output changes and breaking changes first, with migration steps.
4. **Version.** Set the version in `pyproject.toml`, update `SKILL.md`'s stated `schema_version` if it changed, and merge these in a `chore(release): vX.Y.Z` pull request.
5. **CI.** Confirm CI passed on the merge commit on all three operating systems.
6. **Candidate check.** For a release candidate, install from PyPI with `uv tool install` on each operating system and run `doctor`, `inspect`, `zoom` and `diff` on the fixtures.
7. **Tag.** Create an annotated tag on the merge commit: `git tag -a vX.Y.Z -m "vX.Y.Z"`, then push it. The release workflow builds, attests and publishes.
8. **Release notes.** The workflow opens a draft GitHub release with notes generated from pull request labels ([.github/release.yml](../.github/release.yml)). Edit it: summary first, breaking changes, then credit to contributors. Publish it.
9. **Verify.** Install the published version in a clean environment and run one end-to-end command. Verify the attestation as described below.
10. **Announce.** Post in GitHub Discussions. Update the README status line and [PLATFORMS.md](PLATFORMS.md) if support changed.

Never move or delete a published tag, and never delete a PyPI release. Fix a bad release with a new patch version; yank the bad one on PyPI if it is harmful.

## Publishing

[.github/workflows/release.yml](../.github/workflows/release.yml) runs on a pushed `v*` tag:

- builds the sdist and wheel with `uv build`;
- creates a build provenance attestation for the files in `dist/` with `actions/attest-build-provenance`;
- publishes to PyPI with trusted publishing (OpenID Connect), from the `pypi` GitHub environment. No PyPI token is stored in the repository;
- opens a draft GitHub release with the built files attached, marked as a prerelease for `-rc.N` tags.

One-time setup before the first release:

- Register the package on PyPI with a trusted publisher for this repository, workflow `release.yml` and environment `pypi`.
- Create the `pypi` environment in the repository settings, restricted to `v*` tags, with the maintainer as required reviewer.
- Restrict who can create `v*` tags with a tag ruleset.

### Verifying a release

Anyone can check that a file came from this repository's release workflow:

```sh
gh attestation verify <file>.whl --repo Lourdhu02/image-tools-for-coding-agents
```

PyPI also shows the trusted publisher for each file.

### Planned builds for three operating systems

PLAN.md calls for builds for three operating systems. The current plan is one pure-Python wheel tested on Linux, macOS and Windows before release. If standalone executables are added, each needs its own build job per operating system, its own attestation, and its own install check in step 6. See [PLATFORMS.md](PLATFORMS.md#standalone-executables) and [ADR 0008](adr/0008-distribution-pypi-only.md).

## Support window

- Before `1.0.0`: only the latest `0.x` release receives fixes, including security fixes. Upgrade to get a fix.
- At `1.0.0`: the support window for older lines will be written here before release. No version is long-term support by default; that label needs a written end date, supported platforms and a backport policy.
- If the stop rule in [ROADMAP.md](../ROADMAP.md#four-weeks-after-launch-stop-rule) triggers, the latest release keeps receiving security fixes until the project is archived.

Security fixes are prepared privately ([SECURITY.md](../SECURITY.md)), then released as a patch with an advisory. A patch for an older supported line receives its own tests and tag.

Before archiving, publish a final status notice, known risks and a pointer for forks, as described in [GOVERNANCE.md](../GOVERNANCE.md#archiving).

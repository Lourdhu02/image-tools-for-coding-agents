# `doctor`

**Status: Draft**, 18 December 2026. Shared objects and error codes are in [json-output.md](../json-output.md).

## Purpose

Show that the install works and which formats, limits and integrations apply on this machine. Used in bug reports and in the release check on each platform ([RELEASES.md](../../RELEASES.md)).

## Synopsis

Planned: `peekpx doctor`

## Inputs

None.

## Options

None in v0.1.

## Result fields

| Field | Type | Meaning |
|---|---|---|
| `python` | object | `version`, `implementation`. |
| `platform` | object | `system`, `release`, `machine`. |
| `pillow` | object | `version`, `meets_minimum` (boolean, against the floor in [ADR 0007](../../adr/0007-dependency-policy.md)). |
| `formats` | object | `read` and `write`: arrays of format names this build supports, limited to the accepted list. |
| `features` | object | Booleans for `webp`, `avif`, `freetype`, `libjpeg_turbo`, `littlecms`. |
| `limits` | object | `max_pixels_default`, `max_pixels_ceiling`, `webp_max_dimension`. |
| `font` | object | `available` (boolean), `source` (`bundled` or `pillow`). |
| `fit_profiles` | object | `checked_on` date and the list of profile names. |
| `mcp` | object | `installed` (boolean): whether the optional extra is present. |
| `checks` | array | Each: `name`, `ok`, `message`. |

`ok` in the envelope is `true` even if a check fails; failed checks are listed in `checks` and as warnings. Only a crash is an error.

## Errors

`internal_error` only.

## Limits

- Makes no network calls and does not check for newer versions ([ADR 0002](../../adr/0002-local-only-processing.md)).
- Prints no user paths other than the Python executable, so the output is safe to paste into a public issue [I].

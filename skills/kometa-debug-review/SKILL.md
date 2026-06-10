---
name: kometa-debug-review
description: Use whenever the user asks why Kometa YAML fails, asks for review, has indentation problems, has the wrong top-level key, mixed up file types, missing connectors, or wants a broken config repaired. Use this skill aggressively for any Kometa troubleshooting or review request.
metadata:
  short-description: Review and repair broken Kometa YAML
---

# Kometa Debug Review

Review first. Diagnose by file type and structure before suggesting edits.

## Output contract

Always use these sections in this order:

```text
Target file type
valid
wrong file type
wrong nesting
missing dependency
unsafe assumption
fixed YAML
```

If a section has no issue, say `none`.

## Goal

- Name the intended file type.
- Catch wrong top-level keys and wrong indentation.
- Catch valid YAML that sits in the wrong Kometa file.
- Catch missing connector setup for builders.

## High-frequency failures

- `collections:` pasted into `config.yml`
- `playlists:` nested under `libraries`
- `metadata:` used where the user actually wants a collection builder
- `overlay_files` used correctly in `config.yml` but raw `overlays:` body pasted there too
- bad indentation under `overlay:` or under list items
- trying to combine multiple builders in a playlist
- using default-only `template_variables` as if they work everywhere
- Trakt or MDBList builders with no matching connector in `config.yml`
- dynamic collections missing required `type` or `data`
- metadata edits placed at the wrong hierarchy level for seasons, episodes, albums, or tracks

## Review rules

- First decide intended file type.
- Then validate top-level keys for that file type.
- Then validate nesting.
- Then validate external dependency assumptions.
- Then provide the smallest corrected YAML that addresses the real issue.

## Broken config example

```yaml
libraries:
  Movies:
    collection_files:
      - default: basic
collections:
  Trending:
    trakt_trending: 10
```

Diagnosis:

- Target file type: `config.yml`
- wrong file type: `collections:` body belongs in a separate collection file

## Broken overlay example

```yaml
overlays:
  Resolution:
  builder_level: show
    plex_search:
      all:
        resolution.not: 4K
```

Diagnosis:

- Target file type: `overlay file`
- wrong nesting: `builder_level` is aligned incorrectly and the overlay body is malformed

## Good local references

- `evals/fixtures/broken-config-file-boundary.yml`
- `evals/fixtures/broken-overlay-nesting.yml`
- `evals/fixtures/broken-metadata-top-level.yml`
- `evals/fixtures/broken-collection-shape.yml`
- `evals/fixtures/broken-playlist-multi-builder.yml`
- `references/cards/kometa--yaml.md`

## Stopping condition

Finish when the user has a concrete diagnosis and a smallest corrected YAML snippet in the right file type.

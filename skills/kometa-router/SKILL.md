---
name: kometa-router
description: Use whenever the user asks for Kometa help, especially if they want YAML generated, a config reviewed, a file type identified, defaults customized, overlays built, collections built, metadata edited, playlists created, or dynamic collections explained. This skill decides which Kometa file type is involved and routes to the correct domain skill before any YAML is produced.
metadata:
  short-description: Route Kometa requests to the correct file type and domain skill
---

# Kometa Router

Use this skill first for broad or ambiguous Kometa requests.

## Goal

- Identify the target Kometa file type before writing YAML.
- Route to the smallest correct domain skill.
- Prevent the most common mistake: putting valid YAML in the wrong file.

## Output contract

Always start with:

```text
Target file type: <config.yml | collection file | overlay file | metadata file | playlist file>
Chosen skill: <skill-name>
```

Then either:

- produce YAML plus short rationale and caveats, or
- produce a review with sections `valid`, `wrong file type`, `wrong nesting`, `missing dependency`, and `unsafe assumption`

## Routing table

- `config.yml`
  - top-level connectors like `plex`, `tmdb`, `trakt`, `radarr`, `sonarr`
  - root `settings`, `playlist_files`
  - library wiring such as `collection_files`, `metadata_files`, `overlay_files`
  - route to `kometa-config-core`
- default files and `template_variables`
  - route to `kometa-defaults`
- custom overlays, poster placement, text or image overlays, queues
  - route to `kometa-custom-overlays`
- custom collections, builders, filters, templates, collection operations
  - route to `kometa-custom-collections`
- item edits with `metadata:` and `match:`
  - route to `kometa-metadata-files`
- `playlists:` files and cross-library playlist behavior
  - route to `kometa-playlists`
- `dynamic_collections:` blocks
  - route to `kometa-dynamic-collections`
- broken YAML, unknown errors, wrong indentation, wrong file boundaries
  - route to `kometa-debug-review`

## File boundary rules

- `config.yml` does not directly hold `collections:`, `overlays:`, or `metadata:` bodies.
- playlist files are referenced at root `playlist_files`, not under a library.
- collection files may contain `collections`, `dynamic_collections`, `templates`, `external_templates`.
- overlay files may contain `overlays`, `queues`, `templates`, `external_templates`.
- metadata files are for `metadata:` edits, not for collection builders.

## Reference loading

Load only what matches the request:

- `references/cards/config--overview.md` for high-level config orientation
- `references/cards/config--file-blocks.md` and `references/cards/config--libraries-deep.md` for deeper `config.yml` work
- `references/cards/files--overlays.md` and `references/cards/overlays--core.md` for overlay work
- `references/cards/files--collections.md` for generic collection orientation
- `references/cards/collections--core.md` for collection structure and file boundaries
- `references/cards/collections--ordering.md` for collection ordering, `sort_title`, and scheduling
- `references/cards/collections--provider-tmdb.md` for TMDb collection work
- `references/cards/collections--provider-trakt.md` for Trakt collection work
- `references/cards/collections--provider-imdb.md` for IMDb collection work
- `references/cards/collections--provider-plex.md` for Plex-local collection work
- `references/cards/collections--provider-tautulli.md` for Tautulli collection work
- `references/cards/files--playlists.md` for playlist work
- `references/cards/playlists--core.md` for playlist sync and builder rules
- `references/cards/defaults--core.md`, `references/cards/defaults--collections-deep.md`, and `references/cards/defaults--playlist-deep.md` for defaults work
- `references/cards/metadata--matching.md` and `references/cards/metadata--hierarchy.md` for deep metadata work
- `references/cards/dynamic--core.md` and `references/cards/dynamic--types.md` for dynamic collection work
- `references/cards/templates--core.md` when templates or external templates are involved
- `examples/gold/` first for collection generation, then `examples/community/curated/` only if a larger real-world style sample is needed

## Review checklist

When reviewing a snippet:

1. Name the file type it appears to target.
2. Check top-level key validity.
3. Check indentation and list/dictionary shape.
4. Check whether required upstream config exists, such as `trakt` in `config.yml` for a Trakt builder.
5. Check whether the answer should be a patch to an existing file or a standalone file.

## Example routing

**Request:** "Build a Movies config with Plex and TMDb and wire in collection files."

- Target file type: `config.yml`
- Chosen skill: `kometa-config-core`

**Request:** "Make a corner ribbon for new releases."

- Target file type: `overlay file`
- Chosen skill: `kometa-custom-overlays`

**Request:** "Why is this `collections:` block in my `config.yml` failing?"

- Target file type: `config.yml` review
- Chosen skill: `kometa-debug-review`

## Stopping condition

Finish when the correct Kometa file type is explicit and the request has been handed to the smallest correct domain skill.

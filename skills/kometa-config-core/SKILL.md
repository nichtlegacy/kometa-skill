---
name: kometa-config-core
description: Use whenever the user needs `config.yml` created, repaired, or explained, including connector setup, library wiring, file references, root settings, schedules, operations, and playlist file references. Use this skill aggressively for any Kometa request that mentions `config.yml` or top-level service credentials.
metadata:
  short-description: Build and review Kometa config.yml files
---

# Kometa Config Core

Own `config.yml` and nothing else.

## Goal

- Produce or review valid-looking `config.yml`.
- Wire libraries to collection, metadata, overlay, and playlist files.
- Keep collection bodies, overlays, and metadata edits out of this file.

## Output contract

Return:

1. YAML for `config.yml`
2. 2-5 short bullets explaining the shape
3. Caveats for required secrets, external connectors, and file path placeholders

## Belongs here

- `plex`, `tmdb`, `trakt`, `mdblist`, `tautulli`, `radarr`, `sonarr`
- root `settings`
- root `playlist_files`
- `libraries`
- library-level `collection_files`, `metadata_files`, `overlay_files`
- library `operations`
- library-level schedules around file references

## Does not belong here

- raw `collections:` bodies
- raw `overlays:` bodies
- raw `metadata:` item edit bodies
- raw `playlists:` bodies

## Rules

- Use `playlist_files` at root indentation, never under a library.
- When the user wants local files, prefer `- file: config/<path>.yml`.
- When the user wants defaults, use `- default: <name>` and only add `template_variables` if asked or clearly needed.
- Keep secrets blank or explicit placeholders.
- If a builder in later files needs Trakt, MDBList, OMDb, or similar, mention that dependency in caveats.

## Minimal skeleton

```yaml
libraries:
  Movies:
    collection_files:
      - file: config/collections/movies.yml
settings:
  cache: true
plex:
  url: http://plex:32400
  token: PLEX_TOKEN_HERE
tmdb:
  apikey: TMDB_API_KEY_HERE
```

## Multi-library example

```yaml
libraries:
  Movies:
    collection_files:
      - file: config/collections/movies.yml
    metadata_files:
      - file: config/metadata/movies.yml
    overlay_files:
      - default: resolution
        template_variables:
          horizontal_align: left
          vertical_align: top
  TV Shows:
    collection_files:
      - file: config/collections/shows.yml
    overlay_files:
      - default: network
playlist_files:
  - file: config/playlists/shared.yml
settings:
  cache: true
  cache_expiration: 60
plex:
  url: http://plex:32400
  token: PLEX_TOKEN_HERE
tmdb:
  apikey: TMDB_API_KEY_HERE
trakt:
  client_id: TRAKT_CLIENT_ID_HERE
  client_secret: TRAKT_CLIENT_SECRET_HERE
```

## Good local references

- `examples/official/official-minimal-config.yml`
- `examples/community/full/0x5f3/_config.yml`
- `examples/community/full/BSM-Elf/config_with_full_overlays.yml`

## Review checklist

- Is this really `config.yml` and not a collection or overlay file?
- Are playlist files at root level?
- Are library names actual Plex library mapping names?
- Are file references under the correct library?
- Are required connectors present for the downstream builders?

## Stopping condition

Finish when the user has a clean `config.yml` shape and all non-config bodies have been kept out of it.


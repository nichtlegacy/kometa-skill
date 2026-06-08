---
name: kometa-custom-collections
description: Use whenever the user wants a Kometa collection file, builders, filters, templates, collection operations, seasonal collections, chart collections, external list collections, Plex local collections, or collection YAML reviewed or repaired. Use this skill for any request that belongs in a standalone `collections:` file.
metadata:
  short-description: Build and review custom Kometa collection files
---

# Kometa Custom Collections

Own collection files with `collections:` and related templates.

## Goal

- Produce valid-looking collection files.
- Use builders, filters, settings, and collection operations in the right place.
- Keep collection bodies out of `config.yml`.

## Output contract

Return:

1. YAML for a collection file
2. 2-5 short bullets explaining builders, filters, and behavior
3. Caveats for upstream connector dependencies and `build_collection: false` if used

## Belongs here

- `collections:`
- collection-local `templates`
- builder combinations
- filters
- collection settings such as `sync_mode`, `collection_order`, `schedule`
- collection operations such as `radarr_add_missing`, `item_label`, `delete_not_scheduled`

## Does not belong here

- root `libraries:` or connector setup
- playlist-only structures
- item-level metadata edits that should use a metadata file

## Rules

- `collections:` appears once at top level.
- Combining builders is valid for collections, unlike playlists.
- If the user wants library-side wiring to this file, mention the needed `collection_files` entry but keep the actual YAML here focused on the collection file.
- If the user only wants actions like tagging or arr sends, `build_collection: false` is valid and should be named explicitly.

## Example simple collection

```yaml
collections:
  Top 50 Grossing Films of All Time (Worldwide):
    tmdb_list: 10
    collection_order: custom
    sync_mode: sync
```

## Example multi-builder collection

```yaml
collections:
  Trending:
    trakt_trending: 10
    tmdb_trending_daily: 10
    tmdb_trending_weekly: 10
    sort_title: +1_Trending
    sync_mode: sync
    smart_label: random
    summary: Movies Trending across the internet
```

## Example operations-only collection

```yaml
collections:
  Radarr Tags:
    build_collection: false
    radarr_taglist: mytag
    item_label: myplextag
```

## Good local references

- `references/cards/files--collections.md`
- `examples/community/full/Buzzie/Movies/config/collections/Trakt.yml`
- `examples/community/full/Draper/Anime/Charts.yml`
- `examples/community/full/Aldfeu/French.yml`

## Review checklist

- Is the file actually a collection file and not `config.yml`?
- Is `collections:` the correct top-level key?
- Are builders spelled as builder keys, not nested under an invented `builders:` key?
- Are filters and settings under the collection entry, not at top level?

## Stopping condition

Finish when the collection file is valid-looking, the builder dependencies are named, and the user knows whether the result is a real collection or operations-only behavior.

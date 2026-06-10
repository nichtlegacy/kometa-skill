# Plex Local Collections

- Canon: `docs/files/builders/plex/overview.md`, `docs/files/builders/plex/search.md`, `docs/files/builders/plex/sort-options.md`, `docs/files/filters.md`
- Best for: local-library curation, smart collections, fast filters, unwatched/recent/rating-driven slices

## Choose Plex When

- collection should depend only on what already exists in Plex
- user wants smart collections that self-update without re-running third-party lookups
- user wants nested `any` / `all` local rules or multi-sort ordering

## Reliable Patterns

- `smart_filter`: best default for auto-updating smart collections
- `plex_search`: best for manual collections or advanced local search logic with `any` / `all`
- `plex_all: true` plus `filters`: good when you need whole-library filtering
- `plex_collectionless`: special case for visibility workflows

## Rules

- `any` or `all` must be the base of `plex_search`
- `sort_by` stays inside the Plex builder block
- Use lists for multi-sort like `year.desc` then `audience_rating.desc`
- `builder_level` is required for season, episode, album, or track collections

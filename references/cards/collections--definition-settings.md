# Collection Definition Settings Deep

- Canon: `docs/files/settings.md`

## High-Value Long-Tail Controls

- `blank_collection`
- `only_run_on_create`
- `ignore_blank_results`
- `delete_collections_named`
- `changes_webhooks`
- `sync_to_trakt_list`
- `sync_missing_to_trakt_list`
- `tmdb_region`
- `server_preroll`
- `run_again`

## Practical Rules

- `blank_collection: true` is for empty shells or metadata-only definitions
- `build_collection: false` means actions still run even when no Plex collection is created
- `server_preroll` is a collection-file setting used to drive Plex preroll behavior, usually with `build_collection: false`
- `sync_to_trakt_list` mirrors the built result to one Trakt list slug
- `sync_missing_to_trakt_list` extends that mirror to missing items too
- `tmdb_region` only affects the TMDb chart builders that support it
- `ignore_blank_results: true` prevents hard failures on empty builder output

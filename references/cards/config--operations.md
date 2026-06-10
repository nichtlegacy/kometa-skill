# Config Operations

- Canon: `docs/config/operations.md`, `docs/config/libraries.md`

## Core Shape

- `operations:` belongs under a library block in `config.yml`
- one block is fine for steady-state runs
- a YAML list of blocks is valid when each block needs its own `schedule`

## High-Value Operation Families

- asset scan: `assets_for_all`, `assets_for_all_collections`
- rating and field sync: `mass_audience_rating_update`, `mass_critic_rating_update`, `mass_content_rating_update`, `mass_genre_update`
- poster/background sync: `mass_poster_update`, `mass_background_update`
- cleanup and repair: `split_duplicates`, `delete_collections`
- library export and scale: `metadata_backup`, `plex_bulk_edit_batch_size`
- Arr-wide actions: `radarr_add_all`, `sonarr_add_all`, remove-by-tag operations

## Practical Rules

- item art from the asset directory needs `assets_for_all: true`
- `mass_poster_update` plus overlays can create image bloat if it resets posters every run
- `metadata_backup` is for generating or maintaining a metadata file, not a collection file
- use `plex_bulk_edit_batch_size` on large libraries when mass operations are heavy

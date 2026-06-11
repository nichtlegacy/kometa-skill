# Config Operations

- Canon: `docs/config/operations.md`, `docs/config/libraries.md`

## Core Shape

- `operations:` belongs under a library block in `config.yml`
- one block is fine for steady-state runs
- a YAML list of blocks is valid when each block needs its own `schedule`
- a plain mapping cannot take `schedule`; scheduled operation blocks must be list items

## High-Value Operation Families

- asset scan: `assets_for_all`, `assets_for_all_collections`
- rating and field sync: `mass_audience_rating_update`, `mass_critic_rating_update`, `mass_content_rating_update`, `mass_genre_update`
- title and language sync: `mass_original_title_update`, `mass_originally_available_update`, `mass_imdb_parental_labels`
- poster/background sync: `mass_poster_update`, `mass_background_update`
- cleanup and repair: `split_duplicates`, `delete_collections`
- library export and scale: `metadata_backup`, `plex_bulk_edit_batch_size`
- Arr-wide actions: `radarr_add_all`, `sonarr_add_all`, remove-by-tag operations

## Practical Rules

- item art from the asset directory needs `assets_for_all: true`
- unmanaged collection art needs `assets_for_all_collections: true`
- `mass_poster_update` plus overlays can create image bloat if it resets posters every run
- `metadata_backup` is for generating or maintaining a metadata file, not a collection file
- `delete_collections` is strongest when you combine `managed`, `configured`, and optionally `less`
- external-source mass updates can be rate-limited by service tiers; free runs may need to be spread out
- use `plex_bulk_edit_batch_size` on large libraries when mass operations are heavy

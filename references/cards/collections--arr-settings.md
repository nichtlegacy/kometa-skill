# Collection Arr Settings

- Canon: `docs/files/arr.md`, `docs/files/settings.md`

## Two Patterns

- add or manage missing/existing items with `radarr_*` / `sonarr_*`
- edit Arr tags on already-managed items with `item_radarr_tag*` / `item_sonarr_tag*`

## High-Value Controls

- `radarr_add_missing`, `sonarr_add_missing`
- `radarr_add_existing`, `sonarr_add_existing`
- `radarr_folder`, `radarr_quality`, `radarr_tag`, `radarr_search`
- `sonarr_monitor`, `sonarr_quality`, `sonarr_language`, `sonarr_tag`, `sonarr_cutoff_search`
- `item_radarr_tag`, `item_radarr_tag.sync`
- `item_sonarr_tag`, `item_sonarr_tag.sync`

## Practical Rules

- add-missing acts on collection items not yet in Plex
- add-existing acts on collection items already in Plex but not yet in Arr
- item tag edits only affect things that already exist in Arr
- path mapping between Plex and Arr belongs in global/library config, not the collection file

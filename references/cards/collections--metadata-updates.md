# Collection Metadata Updates

- Canon: `docs/files/updates.md`

## What These Change

- collection or playlist summary
- collection poster or background
- collection visibility and sort title
- collection labels, modes, and ordering

## High-Value Controls

- `summary`, `trakt_description`, `tmdb_summary`, `tvdb_summary`, `letterboxd_description`
- `url_poster`, `file_poster`, `tmdb_poster`, `tvdb_poster`
- `url_background`, `file_background`, `tmdb_background`, `tvdb_background`
- `sort_title`, `collection_mode`, `collection_order`
- `visible_home`, `visible_library`, `visible_shared`

## Practical Rules

- these are still collection-file settings, not metadata-file edits
- playlists can use summary and artwork updates, but not the full collection-only surface
- asset art still participates in poster/background priority unless `prioritize_assets` changes the order

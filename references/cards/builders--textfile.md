# Text File Builder

- Canon: `docs/files/builders/textfile/text-file.md`

## What It Accepts

- IMDb IDs or IMDb URLs
- TMDb IDs
- TVDb IDs
- Plex item GUIDs
- typed prefixes like `imdb:`, `tmdb:`, `tvdb:`, `tvdb_season:`, `tvdb_episode:`, `plex:`, `url:`

## Ordering Rules

- `sync_mode: sync` plus `collection_order: custom` preserves text-file order best
- multiple files are concatenated into one logical `text_file` input
- file boundaries do not create separate builder groups

## Show-Part Rules

- `builder_level: season` plus `tvdb_season` targets whole seasons
- `builder_level: episode` plus `tvdb_season` expands to all episodes in that season
- `builder_level: episode` plus `tvdb_episode` targets one specific episode

## Practical Rules

- prefer typed prefixes when mixed library or playlist context would be ambiguous
- use this builder when the source of truth is a hand-curated list, not a live provider query

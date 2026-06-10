# Metadata Matching

- Canon: `docs/files/metadata.md`

## Matching Order Of Preference

- `mapping_id` when the user has a stable TMDb, TVDb, or IMDb identifier
- `match.title` plus `year` when titles are ambiguous
- exact entry name only when ambiguity risk is low

## Movie Match Details

- movie matches support `mapping_id`, `title`, `year`, `edition`, `edition_contains`, `blank_edition`
- use lists for multiple acceptable titles when naming drift exists in Plex

## Show Match Details

- show matches support `mapping_id`, `title`, and `year`
- use `tmdb_show` when a library movie should map to TMDb show metadata

## Safety Rule

- if the user gives a common title with no year or ID, call out ambiguity instead of pretending the match is safe

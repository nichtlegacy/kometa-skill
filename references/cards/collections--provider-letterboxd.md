# Letterboxd Collections

- Canon: `docs/files/builders/letterboxd/overview.md`, `docs/files/builders/letterboxd/list.md`
- Best for: curated movie lists, watched-film pulls, reviewed-film pulls, and owner-note filtering

## Reliable Patterns

- `letterboxd_list`
- `letterboxd_list_details`
- `letterboxd_user_films`
- `letterboxd_user_reviews`

## Rules

- movie-only source
- `limit` is strongly recommended on broad film-search style URLs
- `year`, `rating`, and `note` filters can be applied directly to the builder
- `collection_order: custom` plus `sync_mode: sync` is the safe ranked default

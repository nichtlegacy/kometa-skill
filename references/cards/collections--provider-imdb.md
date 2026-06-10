# IMDb Collections

- Canon: `docs/files/builders/imdb/overview.md`, `docs/files/builders/imdb/search.md`
- Best for: advanced search logic, awards, keywords, interests, chart pulls, watchlists

## Choose IMDb When

- user wants keyword-heavy or awards-heavy search logic
- user wants chart collections like IMDb Top 250
- user has IMDb list IDs, watchlists, title IDs, person IDs, or search requirements

## Reliable Patterns

- `imdb_search`: deepest builder for genre, interests, event, keyword, cast, votes, rating, runtime, date windows
- `imdb_chart`: canonical for IMDb charts
- `imdb_list`: when the user already has a list ID or list URL
- `imdb_watchlist`: user-specific watchlist workflows

## Rules

- Recommend manual verification on IMDb search pages when the query is complex
- `sync_mode: sync` plus `collection_order: custom` is the safe default for ranked IMDb result sets
- Use IMDb IDs or exact option values when possible; free-text guesses are weaker than explicit IDs

# TMDb Collections

- Canon: `docs/files/builders/tmdb/overview.md`, `docs/files/builders/tmdb/discover/movie.md`
- Best for: discover-style curation, charts, companies, keywords, networks, people, region-aware movie/show pulls

## Choose TMDb When

- user wants discover filters such as genre, vote thresholds, dates, keywords, companies, language, region
- user wants chart-like collections such as trending, popular, top rated, upcoming
- user has movie/show IDs, collection IDs, company IDs, keyword IDs, or person IDs

## Reliable Patterns

- `tmdb_discover`: most flexible builder, supports `sort_by`, release windows, votes, providers, countries, languages
- `tmdb_list`: best when the user already has a TMDb list URL or list ID
- `tmdb_collection`: franchise / saga style movie collections
- `tmdb_company`, `tmdb_keyword`, `tmdb_network`: clean for brand, topic, or network-based collections

## Rules

- `sync_mode: sync` plus `collection_order: custom` is usually right for TMDb charts and discover queries
- Discover uses its own `sort_by`; keep it inside `tmdb_discover`
- Commas inside supported discover filters mean AND, pipes mean OR
- `tmdb_region` is a definition setting for some TMDb charts; `region` inside `tmdb_discover` filters discover output

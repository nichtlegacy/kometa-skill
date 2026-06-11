# TMDb Discover Deep

- Canon: `docs/files/builders/tmdb/discover/movie.md`

## High-Value Patterns

- ratings: `vote_average.gte`, `vote_count.gte`
- release windows: `primary_release_date.gte`, `primary_release_date.lte`
- geography: `region`, `with_origin_country`, `with_original_language`
- providers: `with_watch_providers`, `watch_region`, `with_watch_monetization_types`
- discover logic: commas mean AND, pipes mean OR on supported fields

## Practical Rules

- `region` and `watch_region` should use uppercase ISO 3166-1 codes
- `with_watch_providers` is weak without a matching `watch_region`
- keep `sort_by` inside the builder, not at collection root
- use exact numeric IDs when the source field expects IDs rather than names

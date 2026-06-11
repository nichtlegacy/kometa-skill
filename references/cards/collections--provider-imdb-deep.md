# IMDb Search Deep

- Canon: `docs/files/builders/imdb/search.md`

## High-Value Patterns

- interests and keywords: `interests`, `keyword`, `keyword.any`
- list intersection: `list`, `list.any`, `list.not`
- language filters: `language`, `language.primary`
- thresholds: `rating.gte`, `votes.gte`, `runtime.gte`, `popularity.gte`

## Practical Rules

- IMDb language filters use ISO 639-2 codes, not two-letter Plex-style language codes
- IMDb interests accept either the documented key or the interest ID
- for ranked niche collections, pair topic filters with vote or rating floors
- if the query is very complex, ground it against the IMDb search page instead of guessing combinations

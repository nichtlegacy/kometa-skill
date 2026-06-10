# Dynamic Types Deep

- Canon: `docs/files/dynamic_types.md`

## High-Value Types

- `tmdb_collection`: build franchise collections from items already in the library
- `tmdb_popular_people`: build actor/person collections from TMDb popular people
- `genre`, `country`, `network`, `decade`, `year`: classic library-driven fan-out
- `imdb_awards`: year-based awards collections with `event_id`, `starting`, and `ending`
- `letterboxd_user_lists`: build collections from one or more Letterboxd users' lists

## Data Rules

- some types do not use `data`
- some types require `data`, often as a number or dictionary
- if the type needs external provider access, call that out before acting like it is self-contained

## Template Rule

- default templates are fine for basic fan-out
- switch to a custom template when the user needs different builders, different sorting, or different metadata updates per generated collection

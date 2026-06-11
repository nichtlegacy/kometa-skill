# Letterboxd Deep

- Canon: `docs/files/builders/letterboxd/list.md`, `docs/files/builders/letterboxd/user_films.md`, `docs/files/builders/letterboxd/user_reviews.md`

## High-Value Patterns

- `letterboxd_list_details` for curated list URLs plus details
- `year`, `rating`, and `note` filters directly on the builder
- `letterboxd_user_films` and `letterboxd_user_reviews` for account-centric pulls

## Practical Rules

- this provider is movie-only
- broad user-film pulls usually need a `limit`
- `note` is useful when the user tags or annotates films inside Letterboxd
- if the user expects TV support, route away before generating movie-only YAML

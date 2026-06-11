# Trakt Provider Deep

- Canon: `docs/files/builders/trakt/list.md`, `docs/files/builders/trakt/chart.md`, `docs/files/builders/trakt/recommendations.md`

## High-Value Patterns

- `trakt_list`: public or private list URLs in normal browser form
- `trakt_list_details`: same list pull plus description import
- `trakt_chart`: `chart`, `time_period`, `limit`, `years`, `genres`, `languages`
- `trakt_recommendations`: personalized recommendation pulls

## Practical Rules

- private lists require Trakt auth but still use the normal browser URL
- do not use Trakt share links
- `time_period` does not apply to `trending` or `popular` chart types
- `trakt_recommendations` implies a stronger auth dependency than plain public charts

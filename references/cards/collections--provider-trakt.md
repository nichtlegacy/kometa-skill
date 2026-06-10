# Trakt Collections

- Canon: `docs/files/builders/trakt/overview.md`, `docs/files/builders/trakt/list.md`, `docs/files/settings.md`
- Best for: user-curated lists, personal recommendations, public charts, community ranking flows

## Choose Trakt When

- user already has a Trakt list URL
- user wants Trakt charts, box office, or recommendation-based pulls
- user wants private lists and already has Trakt auth configured

## Reliable Patterns

- `trakt_list`: strongest default for named public or private lists
- `trakt_list_details`: same as list, but also imports collection description from the first list
- `trakt_chart`: use for chart-based ranking flows
- `trakt_recommendations`: personalized, so call out auth dependency

## Rules

- Trakt config is required for all Trakt builders
- Use normal browser list URLs, not Trakt share URLs
- `collection_order: custom` usually fits best because list order matters
- `smart_label` is a good match when the user wants a smart Plex collection from a third-party list

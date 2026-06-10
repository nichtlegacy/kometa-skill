# Tautulli Collections

- Canon: `docs/files/builders/tautulli/overview.md`, `docs/files/builders/tautulli/popular.md`
- Best for: popularity and watch-history-driven collections from actual Plex usage

## Choose Tautulli When

- user wants most watched or most popular collections based on real server activity
- user wants time-windowed popularity like 30-day or 90-day usage

## Reliable Patterns

- `tautulli_popular`: popularity across users / plays
- `tautulli_watched`: most watched items

## Rules

- Tautulli config is required
- `list_days` and `list_size` are the main knobs
- `sync_mode: sync` plus `collection_order: custom` usually fits because these lists are ranked and moving
- Tautulli can be combined with another builder, but say clearly when ranking source order stops being the only signal

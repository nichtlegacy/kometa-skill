# MDBList Collections

- Canon: `docs/files/builders/mdblist/overview.md`, `docs/files/builders/mdblist/list.md`
- Best for: ranked aggregator lists and rich cross-source sort orders

## Reliable Patterns

- `mdblist_list: <url>`
- `mdblist_list` object with `url`, `limit`, and `sort_by`

## Rules

- multiple values are supported only as a YAML list, not a comma string
- use `collection_order: custom` if MDBList sorting should be preserved in Plex
- MDBList freshness can lag behind upstream sites
- external mirrored lists may depend on API-key ownership or public external-list settings

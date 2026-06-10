# TVDb Collections

- Canon: `docs/files/builders/tvdb/overview.md`, `docs/files/builders/tvdb/list.md`
- Best for: TVDb lists, user lists, and direct TVDb movie/show anchors

## Reliable Patterns

- `tvdb_list`
- `tvdb_list_details`
- `tvdb_show`
- `tvdb_movie`

## Rules

- `sync_mode: sync` plus `collection_order: custom` is the usual list default
- `tvdb_list_details` can import details from the first list
- TVDb list URLs and user-list URLs both work

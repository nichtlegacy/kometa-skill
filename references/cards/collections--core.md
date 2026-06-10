# Collection Core

- Scope: standalone `collections:` files only
- Canon: `docs/files/collections.md`, `docs/files/settings.md`, `docs/files/filters.md`

## File Boundary

- Belongs here: `collections:`, collection-local `templates`, builders, `filters`, definition settings, collection operations
- Does not belong here: root `libraries:`, Plex/TMDb/Trakt connector auth, playlist-only YAML, metadata edits
- If the user asks for `config.yml`, reference the collection file from `collection_files:` instead of pasting collection bodies into config

## Reliable Shape

```yaml
collections:
  Example Name:
    builder_key: builder_value
    filters:
      field: value
    sync_mode: sync
    collection_order: custom
```

## Key Definition Settings

- `sync_mode`: usually `sync` for external ranked lists, `append` for additive curation
- `collection_order`: use `custom` when upstream order matters; use `alpha` or Plex sort options when local order should win
- `schedule`: collection-level run schedule; default is `daily`
- `smart_label`: turns third-party builder results into a Plex smart collection
- `build_collection: false`: valid for operations-only or Arr workflows
- `delete_not_scheduled`: useful with seasonal or rotating collections

## Gotchas

- `filters` do nothing without at least one builder
- `collection_order: custom.asc` or `custom.desc` only works when the collection has a single builder
- `schedule` on collection files is valid; overlays are the file type that cannot be scheduled individually

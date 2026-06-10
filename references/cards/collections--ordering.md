# Collection Ordering

- Canon: `docs/files/updates.md`, `docs/files/settings.md`, `docs/files/builders/plex/sort-options.md`, `docs/config/schedule.md`

## Use The Right Lever

- Builder `sort_by`: controls how a builder query returns items
- `collection_order`: controls how Plex orders items inside the collection
- `sort_title`: controls where the collection itself sits in the library
- `schedule`: controls when the definition runs, not when Kometa starts

## Practical Rules

- Use `collection_order: custom` when TMDb/Trakt/IMDb/Tautulli rank already matters
- Use Plex sort options like `release.desc`, `audience_rating.desc`, or `title.asc` when local Plex order should decide
- Use `sort_title: +...` to promote a collection, `sort_title: ~...` to demote it
- Use `smart_label.sort_by` when you want a smart collection backed by a third-party builder

## Constraints

- `custom.asc` and `custom.desc` require a single builder
- Smart collections cannot use classic custom builder order the same way manual collections can
- If you need file-level scheduling, do that in the `collection_files` block in `config.yml`; if you need collection-level scheduling, do it inside the collection entry

## Good Defaults

```yaml
collection_order: custom
sync_mode: sync
sort_title: +10_My Ranked Collection
```

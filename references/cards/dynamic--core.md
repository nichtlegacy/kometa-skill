# Dynamic Collections Core

- Canon: `docs/files/dynamic.md`, `docs/files/dynamic_types.md`

## Mental Model

- one `dynamic_collections:` entry fans out into many normal collections
- `type` chooses the source of keys
- optional `data` configures types that need extra input
- generated collections use either the default template for that type or a custom `template`

## Key Vocabulary

- `key`: raw dynamic value, often an ID or source value
- `key_name`: display name after overrides and prefix/suffix cleanup
- `title_format`: final naming template for generated collections

## Best Levers

- `exclude` and `include`: prune what gets generated
- `addons`: merge multiple keys into one parent collection
- `key_name_override`, `remove_prefix`, `remove_suffix`, `title_override`: naming cleanup
- `template_variables`: per-key template tuning, with `default` as a fallback

# Config Libraries Deep

- Canon: `docs/config/libraries.md`

## High-Value Library Attributes

- `collection_files`
- `metadata_files`
- `overlay_files`
- `operations`
- `template_variables`
- `schedule`
- `language`
- `remove_overlays`
- `report_path`

## Practical Rules

- library mapping names should match Plex library names unless `library_name` overrides them
- library `template_variables` flow into every file in that library
- `schedule` at library level gates the whole library run
- `remove_overlays: true` is cleanup behavior, not a normal steady-state default

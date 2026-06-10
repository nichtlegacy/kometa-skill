# External Templates

- Canon: `docs/files/templates.md`, `docs/config/files.md`

## Pattern

- define `templates:` in one file
- import them with `external_templates:`
- call them from collections, playlists, metadata files, or overlays

## Rules

- `external_templates` uses normal file-block mechanics
- imported template names must match exactly
- this is best when multiple files should share one builder or formatting skeleton

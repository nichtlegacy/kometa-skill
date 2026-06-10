# Defaults Core

- Scope: built-in `default:` references only
- Canon: `docs/defaults/guide.md`, `docs/defaults/collections.md`, `docs/defaults/playlist.md`

## Use Defaults When

- user wants built-in collection, overlay, or playlist packs
- user wants to toggle built-in keys on or off
- user wants shared `template_variables` without writing custom files

## Hard Rules

- call defaults from `collection_files`, `overlay_files`, or `playlist_files`
- `template_variables` in this style are for defaults; custom files do not gain this behavior automatically
- per-key variables like `use_top` or `visible_library_top` target one key
- file-wide variables like `collection_order` or `schedule` affect the whole default file

## Good Default Questions

- Is the user customizing one built-in key or the whole pack?
- Does the user actually need a custom collection/overlay file instead?
- Does the target belong under a library block or root `playlist_files`?

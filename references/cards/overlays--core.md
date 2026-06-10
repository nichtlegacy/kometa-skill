# Overlays Core

- Canon: `docs/files/overlays.md`, `docs/kometa/guides/overlays.md`, `docs/defaults/overlays.md`

## Hard Rules

- `overlays:` appears once at top level in an overlay file
- overlays are computed at the whole-library level
- overlay files that should stack must run in the same Kometa run
- do not schedule overlay files individually; use library `schedule_overlays`

## Runtime Realities

- `reapply_overlays: true` increases runtime and image bloat
- `remove_overlays: true` is for cleanup
- changing poster art outside Kometa can confuse overlay state
- asset directories are the safest source of truth for clean art

## Good Uses

- text overlays
- image overlays
- weighted ribbon/status stacks
- season or episode overlays via `builder_level`

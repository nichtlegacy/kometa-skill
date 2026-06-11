# Overlay Clean Art Workflow

- Canon: `docs/kometa/guides/overlays.md`, `docs/kometa/guides/assets.md`, `docs/files/overlays.md`

## Source Of Truth

- safest steady-state workflow: asset directory plus overlays
- with asset art present, Kometa uses that asset as clean art
- without asset art, Kometa backs up clean posters under `config/overlays/LIBRARY_NAME Original Posters/`

## Practical Rules

- to swap artwork after overlays exist, prefer dropping new art into the asset directory
- pair that with `assets_for_all: true` and `prioritize_assets: true`
- `reapply_overlays: true` is a temporary repair knob, not a normal default
- `mass_poster_update` can reset art and trigger fresh overlay uploads, so use carefully around overlays
- if Plex art was changed manually, removing the `Overlay` label from the item can force Kometa to treat it as clean art again
- seasons and episodes often fail because Plex hands back already-overlaid parent art
- corrupt `Original Posters` backups are a storage or backup problem, not a setting-toggle problem

# Default Overlay Packs

- Canon: `docs/defaults/overlays.md`, `docs/defaults/overlay_variables.md`

## Pack Patterns

- one default call often generates many overlay keys
- per-key toggles usually follow `use_<key>`
- per-key priority overrides usually follow `weight_<key>`
- shared placement variables often apply across the full pack

## High-Value Packs

- `resolution`: codec, HDR, and edition markers
- `audio_codec`: audio format badges with weight conflicts
- `ratings`: poster ratings that often depend on mass rating operations
- `ribbon` and `streaming`: shared-corner packs where weight matters
- `network`, `studio`, `episode_info`, `runtimes`: show, season, or episode-friendly defaults

## Practical Rules

- use `builder_level` inside `template_variables` for season or episode default overlays
- use `weight_<key>` when multiple generated overlays can fight for the same slot
- use per-key toggles to trim noisy overlays before writing a custom overlay file
- if the user wants arbitrary placement logic or custom selectors, route to a custom overlay file

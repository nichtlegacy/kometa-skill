# Default Streaming Pack

- Canon: `docs/defaults/overlays/streaming.md`

## High-Value Variables

- `originals_only`
- `use_<service>`
- `weight_<service>`
- shared overlay placement variables

## Practical Rules

- `originals_only: true` switches the source to Kometa-maintained MDBLists
- without `originals_only`, the pack uses TMDb discover data
- regional service availability is baked into the pack and some keys are region-gated
- use `weight_<service>` when multiple streaming overlays can compete for one slot

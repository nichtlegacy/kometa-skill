# Default Ratings Pack

- Canon: `docs/defaults/overlays/ratings.md`, `docs/kometa/guides/ratings.md`, `docs/config/operations.md`

## High-Value Variables

- `rating1`, `rating2`, `rating3`
- `rating1_image`, `rating2_image`, `rating3_image`
- `horizontal_position`
- `builder_level`
- per-rating style overrides like `rating1_horizontal_offset`

## Hard Rules

- this pack needs explicit template variables or it will not apply overlays
- it reads ratings already stored in Plex; it does not fetch them directly
- matching `mass_*_rating_update` operations are usually required for meaningful output
- episode ratings need `builder_level: episode` plus episode rating operations

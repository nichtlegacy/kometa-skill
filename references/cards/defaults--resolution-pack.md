# Default Resolution Pack

- Canon: `docs/defaults/overlays/resolution.md`

## High-Value Variables

- `use_1080p`, `use_720p`, `use_576p`, `use_480p`
- `use_dv`, `use_hdr`, `use_hlg`, `use_dvhdrplus`
- edition toggles like `use_extended`, `use_imax`, `use_directors`
- `builder_level`

## Practical Rules

- this pack reads Plex resolution and edition data, not third-party metadata
- on 4K-only libraries, disabling lower-resolution keys can reduce wasted work
- edition overlays rely on Plex edition values or TRaSH-style filenames
- dovetail overlays are internal implementation details, not user-facing switches

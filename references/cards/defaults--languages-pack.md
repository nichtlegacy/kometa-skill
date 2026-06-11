# Default Languages Pack

- Canon: `docs/defaults/overlays/languages.md`

## High-Value Variables

- `languages`
- `use_subtitles`
- `style`
- shared placement variables

## Practical Rules

- `languages` should use ISO 639-1 style codes such as `en`, `de`, or `ja`
- `use_subtitles: true` switches the pack from audio-track matching to subtitle-track matching
- `style` selects among round, square, and half variants
- this pack reads track names from Plex/file metadata, so naming quality affects results

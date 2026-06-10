# Dynamic Library-Derived Types

- Canon: `docs/files/dynamic_types.md`

## High-Value Types

- `genre`
- `country`
- `network`
- `resolution`
- `audio_language`
- `subtitle_language`
- `edition`
- `studio`

## Practical Rules

- these types do not need `data`
- `audio_language` and `subtitle_language` generate one collection per detected language in the library
- `edition` is movie-only and keys come from actual edition values in Plex
- the default templates usually produce smart filters, so call that out if the user expects static ranked collections

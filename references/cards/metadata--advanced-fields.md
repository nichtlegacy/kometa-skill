# Metadata Advanced Fields

- Canon: `docs/files/metadata.md`

## High-Value Advanced Edits

- `edition`
- `metadata_language`
- `audio_language`
- `subtitle_language`
- `use_original_title`
- `episode_ordering`
- `episode_sorting`
- `keep_episodes`
- `season_display`
- `credits_detection`

## Practical Rules

- movie matching can use `edition`, `edition_contains`, and `blank_edition`
- number-only mapping names like `9` or `24` should be quoted if they are titles rather than IDs
- show policy fields such as `keep_episodes` and `episode_ordering` belong at the show level
- season language and subtitle preferences belong in nested season blocks when the scope is seasonal

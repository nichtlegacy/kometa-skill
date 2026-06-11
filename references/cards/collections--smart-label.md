# Smart Label Collections

- Canon: `docs/files/settings.md`, `docs/files/collections.md`

## What It Does

- Kometa gathers items from a normal builder
- Kometa applies a label matching `<<smart_label>>`
- Kometa then creates a Plex smart collection that searches for that label

## Valid Shapes

- short form: `smart_label: release.desc`
- full form: `smart_label:` with `sort_by` and smart-filter criteria under `all` or `any`

## Practical Rules

- use it when third-party builder results should stay self-updating inside Plex
- keep at least one real builder such as `trakt_list` or `tmdb_list`; `smart_label` is not a standalone source
- extra smart criteria like `unplayed: true` belong under the `smart_label` mapping, not beside it
- do not treat it like manual custom ordering; smart collections sort by smart-filter logic

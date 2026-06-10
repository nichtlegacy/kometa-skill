# Arr Collections

- Canon: `docs/files/builders/radarr/overview.md`, `docs/files/builders/sonarr/overview.md`
- Best for: local Arr-managed subsets, tag-based grouping, and operations-first workflows

## Reliable Patterns

- `radarr_all`
- `radarr_taglist`
- `sonarr_all`
- `sonarr_taglist`

## Rules

- Radarr config is required for Radarr builders
- Sonarr config is required for Sonarr builders
- empty tag values mean “items without tags”
- these builders pair well with `build_collection: false` when the real goal is labeling or Arr actions

# Collection Reporting And Reruns

- Canon: `docs/files/settings.md`, `docs/config/settings.md`

## High-Value Definition Toggles

- `save_report`
- `show_missing`
- `show_filtered`
- `show_unfiltered`
- `only_filter_missing`
- `missing_only_released`
- `run_again`
- `build_collection: false`

## Practical Rules

- these settings can live on a collection definition
- `report_path` does not belong here; it belongs in the library config
- `run_again: true` is useful when missing items are sent to Radarr or Sonarr first
- `build_collection: false` is valid when the real goal is labels, Arr actions, or cleanup workflows

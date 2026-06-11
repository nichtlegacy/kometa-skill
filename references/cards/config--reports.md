# Config Reports

- Canon: `docs/config/libraries.md`, `docs/config/settings.md`, `docs/files/settings.md`

## Reporting Levers

- `report_path`: library-level destination for the YAML report file
- `save_report`: whether missing, added, removed, and filtered report data is written
- `show_missing`: print missing items during runs
- `show_filtered`: print items removed by filters
- `show_unfiltered`: print items that survived filtering
- `only_filter_missing`: only apply supported filters to missing-item handling
- `missing_only_released`: exclude unreleased items from missing handling

## Practical Rules

- keep `report_path` under the library, not under root `settings:`
- `save_report` and `show_missing` can be expensive on big libraries
- collection and playlist definitions can override reporting toggles, but not `report_path`
- file blocks cannot take `report_path`
- use `only_filter_missing` when filters should gate Radarr/Sonarr missing-item pushes rather than the built collection itself

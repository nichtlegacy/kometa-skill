# Config Asset Workflow

- Canon: `docs/kometa/guides/assets.md`, `docs/config/settings.md`, `docs/config/operations.md`

## Core Knobs

- `asset_directory`: one path or YAML list of paths
- `asset_folders`: folder-per-item vs flat filenames
- `asset_depth`: how deep Kometa searches under each asset root
- `create_asset_folders`: create missing item folders inside existing asset roots
- `prioritize_assets`: use assets as the clean-art source of truth
- `show_missing_assets`: quiet missing-art warnings when wanted

## Hard Rules

- movie and show item assets require media to live in individual folders
- collection assets use the collection mapping name unless `name_mapping` overrides it
- Kometa can create item folders inside an asset root, but not the asset root itself
- container or remote runs need the asset path mounted and visible to Kometa

## Workflow Rules

- item assets need `assets_for_all: true`
- unmanaged collection assets need `assets_for_all_collections: true`
- asset-first overlays are the safest poster workflow because the asset becomes the clean-art source
- if assets never apply, check folder names before changing random overlay settings

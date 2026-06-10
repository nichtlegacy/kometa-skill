# Config File Blocks

- Canon: `docs/config/files.md`, `docs/config/playlists.md`

## Location Types

- `file`: one local YAML file
- `folder`: all local YAML files in a directory
- `url`: direct raw YAML URL
- `default`: built-in Kometa default
- `git`: path in Community-Configs
- `repo`: path in a configured custom repo

## Block Attributes

- `template_variables`: pass variables into templates used by that file
- `schedule`: schedule a collection, metadata, or playlist file block
- `asset_directory`: asset path just for that file block

## Hard Rule

- overlay files cannot be individually scheduled; use library `schedule_overlays` instead

# Templates Core

- Canon: `docs/files/templates.md`

## Where Templates Apply

- collections
- playlists
- metadata files
- overlay files

## High-Value Controls

- `default`: set fallback values for template variables
- `optional`: drop template-driven attributes when a variable is not provided
- `conditionals`: derive variables from other variables
- `move_prefix`: normalize sorting for collection or playlist names
- `external_templates`: import template definitions from another file

## Hard Rules

- templates cannot nest `template` calls
- `default` and `optional` cannot be used on the same variable
- if a user wants defaults-style `template_variables`, do not confuse that with general templates

# Template Reuse Patterns

- Canon: `docs/files/templates.md`, `docs/config/files.md`

## Preferred Flow

- keep shared `templates:` in one file
- import them with `external_templates:`
- pass only the variables that differ per collection, playlist, metadata entry, or overlay

## Good Uses

- actor or studio collection families
- repeated overlay badge layouts
- shared playlist formatting
- dynamic collection templates with per-key overrides

## Hard Rules

- templates cannot nest another `template` call
- `external_templates` belongs in the same standalone file that uses the imported templates
- defaults-style `template_variables` are not the same thing as template-local `default`, `optional`, or `conditionals`

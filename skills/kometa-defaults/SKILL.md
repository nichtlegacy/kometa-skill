---
name: kometa-defaults
description: Use whenever the user wants built-in Kometa defaults, `default:` file references, `template_variables`, shared overlay variables, shared collection variables, or per-key overrides. Use this skill for both collection defaults and overlay defaults before inventing a custom file.
metadata:
  short-description: Configure Kometa defaults and template_variables safely
---

# Kometa Defaults

Use built-in defaults before inventing custom YAML when the request fits.

## Goal

- Generate `default:` entries with correct `template_variables`.
- Explain what is inherited and what is overridden.
- Keep default customization in `config.yml` file references, not inside a fake custom file.

## Output contract

Return:

1. YAML snippet in the file where it belongs, usually a `config.yml` file-reference block
2. Short bullets for why the chosen default fits
3. Caveats for file-specific versus shared template variables

## Rules

- Defaults are called from `collection_files`, `overlay_files`, or `playlist_files`.
- `template_variables` here are specific to defaults. Do not imply that arbitrary custom files magically support them.
- Prefer a single default entry per block unless the user asked for a larger stack.
- If the user wants one default key disabled or customized, use its `use_<key>` or per-key visibility variables when documented.

## Example collection defaults

```yaml
libraries:
  Movies:
    collection_files:
      - default: imdb
        template_variables:
          use_popular: false
          use_lowest: false
          visible_library_top: true
          visible_home_top: true
          visible_shared_top: true
```

## Example overlay defaults

```yaml
libraries:
  Movies:
    overlay_files:
      - default: resolution
        template_variables:
          use_480p: false
          use_edition: false
          horizontal_align: left
          vertical_align: top
          back_color: "#00000000"
```

## When to push back

- If the user wants a shape not supported by a default, say so and route to `kometa-custom-overlays` or `kometa-custom-collections`.
- If the user tries to place `template_variables` inside a standalone custom collection or overlay file that does not define templates, call that out.

## Good local references

- `references/cards/defaults--guide.md`
- `references/cards/defaults--overlay_variables.md`
- `references/cards/defaults--overlay_text_variables.md`
- `examples/community/full/BSM-Elf/config_with_full_overlays.yml`

## Review checklist

- Is the default being called from the correct file-reference list?
- Are template variables attached to the list entry, not misplaced deeper in the file?
- Is the request about a built-in default or actually a custom overlay/collection?

## Stopping condition

Finish when the default call and variable overrides are valid-looking and the user understands whether the behavior is inherited or customized.

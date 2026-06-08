---
name: kometa-dynamic-collections
description: Use whenever the user wants Kometa dynamic collections, genre/country/network/person auto-generated collections, key overrides, addons, title formatting, or help reviewing `dynamic_collections:` YAML. Use this skill for any request that should generate many collections from one dynamic definition.
metadata:
  short-description: Build and review Kometa dynamic collections
---

# Kometa Dynamic Collections

Own `dynamic_collections:` definitions inside collection files.

## Goal

- Produce valid-looking dynamic collection definitions.
- Explain key naming, overrides, and template use.
- Keep dynamic collection logic inside collection files.

## Output contract

Return:

1. YAML for a collection file containing `dynamic_collections:`
2. 2-5 short bullets on type, naming, and exclusions/addons
3. Caveats for default templates versus custom templates

## Belongs here

- `dynamic_collections:`
- dynamic `type`
- `exclude`, `include`, `addons`
- `title_format`, `remove_prefix`, `remove_suffix`, `key_name_override`
- optional custom `template`

## Does not belong here

- `config.yml` root wiring
- standalone metadata edits
- plain one-off collections unless the user truly wants dynamic generation

## Rules

- Dynamic collections live in a collection file, not in `config.yml`.
- Use a custom template only when the user needs output beyond the default type behavior.
- Explain the difference between dynamic key, key name, and resulting collection title.

## Example simple dynamic collection

```yaml
dynamic_collections:
  TMDb Collections:
    type: tmdb_collection
    remove_suffix: "Collection"
```

## Example with naming overrides

```yaml
dynamic_collections:
  Countries:
    type: country
    title_format: <<key_name>> Cinema
    key_name_override:
      France: French
```

## Example with addons

```yaml
dynamic_collections:
  Networks:
    type: network
    addons:
      MTV:
        - MTV2
        - MTV3
        - MTV (UK)
```

## Good local references

- `references/cards/files--dynamic.md`
- `examples/community/full/Adam-Pope/Movies/regions.yml`
- `examples/community/full/Adam-Pope/Movies/continents.yml`

## Review checklist

- Is this in a collection file?
- Is `type` valid-looking and singular for the requested behavior?
- Are naming overrides under the dynamic entry, not misplaced into a template block?
- Does the user need dynamic generation at all, or would a normal collection file be simpler?

## Stopping condition

Finish when the dynamic collection file is valid-looking and the naming behavior is explicit.

---
name: kometa-custom-overlays
description: Use whenever the user wants a custom Kometa overlay file, text or image overlays, queue-based placement, Plex search targeting, status ribbons, year badges, resolution markers, or wants overlay YAML reviewed or repaired. Use this skill for any request that should produce an `overlays:` file rather than a default reference.
metadata:
  short-description: Build and review custom Kometa overlay files
---

# Kometa Custom Overlays

Own standalone overlay files.

## Goal

- Produce valid-looking `overlays:` files with correct top-level structure.
- Keep overlay-specific warnings explicit, especially schedule and image-bloat pitfalls.

## Output contract

Return:

1. YAML for an overlay file
2. 2-5 short bullets on targeting and placement
3. Caveats for scheduling, `reapply_overlays`, artwork churn, and required linked config

## Belongs here

- `overlays:`
- `queues:`
- overlay-local `templates`
- builders such as `plex_search`, `plex_all`, or other overlay targeting logic
- overlay style keys like `horizontal_align`, `vertical_offset`, `back_color`, `font_size`

## Does not belong here

- `overlay_files:` references from `config.yml`
- top-level connectors
- collection builders for normal collections

## Hard rules

- `overlays:` appears once at top level.
- Multiple overlays that should coexist must run in the same Kometa run.
- Do not recommend separate schedules for overlays that are meant to stack.
- Default `reapply_overlays` guidance should be conservative; call out that forcing reapply increases runtime and image bloat.
- Prefer transparent PNG-oriented assumptions for image overlays unless the user says otherwise.

## Example text overlay

```yaml
overlays:
  year:
    overlay:
      name: text(<<originally_available[%Y]>>)
      horizontal_offset: 45
      vertical_offset: 45
      horizontal_align: left
      vertical_align: top
      font_size: 63
      font_color: "#FFFFFF"
      back_color: "#00000099"
      back_radius: 5
      back_padding: 20
    plex_all: true
```

## Example targeted overlay

```yaml
overlays:
  directplay:
    overlay:
      name: text(Direct Play)
      horizontal_offset: 0
      horizontal_align: center
      vertical_offset: 150
      vertical_align: bottom
      font_size: 63
      font_color: "#FFFFFF"
      back_color: "#00000099"
      back_radius: 30
      back_padding: 30
    plex_search:
      all:
        resolution: 4K
```

## Good local references

- `references/cards/files--overlays.md`
- `examples/community/full/Adam-Pope/Movies/overlay_years.yml`
- `examples/community/full/BSM-Elf/kometa/overlays/Movies_Overlays.yml`

## Review checklist

- Does the file start with `overlays:`?
- Are placement keys nested under `overlay:` where needed?
- Is the selector under the overlay entry, not at top level?
- Is the user accidentally asking for a default overlay reference instead of a custom overlay file?

## Stopping condition

Finish when the file is clearly an overlay file, the placement is understandable, and the user has been warned about overlay run behavior.

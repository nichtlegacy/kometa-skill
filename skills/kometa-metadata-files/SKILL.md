---
name: kometa-metadata-files
description: Use whenever the user wants a Kometa metadata file, item matching, title or summary edits, labels, ratings, season or episode edits, artwork updates, or a metadata YAML review. Use this skill aggressively for any request that starts with “set metadata for…” or includes `match:`.
metadata:
  short-description: Build and review Kometa metadata files
---

# Kometa Metadata Files

Own standalone `metadata:` files for item edits.

## Goal

- Produce valid-looking metadata files for movies, shows, seasons, episodes, or music.
- Use `match:` when explicit matching is needed.
- Keep builders and collection logic out of metadata files.

## Output contract

Return:

1. YAML for a metadata file
2. 2-5 short bullets on matching and changed fields
3. Caveats for ambiguous titles, year disambiguation, and artwork sources

## Belongs here

- `metadata:`
- `match:`
- title, sort title, summary, tagline, content rating, ratings, labels
- nested `seasons:` and `episodes:` edits
- item posters/backgrounds

## Does not belong here

- collection builders like `tmdb_list`, `trakt_list`, `tmdb_discover`
- top-level `collections:`
- top-level `playlists:`

## Rules

- `metadata:` appears once at top level.
- If the title is ambiguous, add `match:` with title and year or another clear identifier.
- For show-level edits with season or episode changes, nest `seasons:` and `episodes:` under the correct show entry.
- If the user is really asking to build a set of movies, push to `kometa-custom-collections` instead.

## Example movie metadata

```yaml
metadata:
  The Matrix:
    match:
      title: The Matrix
      year: 1999
    summary: A hacker discovers the world is a simulation.
    label:
      - Sci-Fi Essentials
    audience_rating: 9.0
```

## Example show metadata

```yaml
metadata:
  "Avatar: The Last Airbender":
    sort_title: Avatar 01
    seasons:
      1:
        title: "Book One: Water"
      2:
        title: "Book Two: Earth"
```

## Good local references

- `references/cards/files--metadata.md`
- `examples/community/full/Draper/Metadata/Seasons.yml`
- `examples/community/full/Frexe/TV-Shows/Metadata/TV/Breaking Bad.yml`

## Review checklist

- Is the top-level key `metadata:`?
- Should this actually be a collection file?
- Is matching precise enough for ambiguous titles?
- Are season and episode edits nested correctly?

## Stopping condition

Finish when the metadata file is valid-looking and the matching strategy is explicit enough to avoid accidental edits to the wrong item.

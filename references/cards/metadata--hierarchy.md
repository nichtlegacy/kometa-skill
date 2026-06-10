# Metadata Hierarchy

- Canon: `docs/files/metadata.md`

## Nested Shapes

- show-level edits can contain `seasons:`
- each season block can contain `episodes:`
- music artists can contain `albums:`, which can contain `tracks:`

## Practical Rules

- keep season and episode edits nested under the show entry
- use season numbers or episode numbers where possible
- use track numbers or track titles when appropriate for music
- metadata files edit existing items; they do not build sets of items

## Common Mistakes

- putting `collections:` at top level instead of `metadata:`
- putting season edits at top level
- using builder keys like `tmdb_list` inside metadata files

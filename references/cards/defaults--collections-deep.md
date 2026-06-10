# Default Collections Deep

- Canon: `docs/defaults/guide.md`, `docs/defaults/collections.md`

## High-Value Variables

- `use_<key>`: enable or disable one generated collection
- `visible_library_<key>`, `visible_home_<key>`, `visible_shared_<key>`: pin behavior for one key
- `collection_order`: file-wide order override for the default file
- `schedule`: file-wide schedule override for the default file
- `collection_section`: move a default file's sort section
- `use_separator`: toggle separators globally per library or per default call
- `data`: structured file-specific payload for defaults that expose rich tuning

## Separator Rules

- most default collection files use separators
- `use_separator: false` can be set at library level or per default call
- chart and award separators are their own files; other separators usually ride with their file

## Ordering Rules

- defaults often encode `sort_title` through `collection_section`
- changing `collection_section` changes where the whole default section sits in Plex
- use file-wide `collection_order` only when the default explicitly supports it

# Default Collection Packs

- Canon: `docs/defaults/collections.md`, `docs/defaults/movie/seasonal.md`

## Pack Patterns

- collection packs usually generate many keys from one `default:` call
- per-key toggles follow the `use_<key>` pattern
- per-key visibility overrides follow `visible_library_<key>`, `visible_home_<key>`, or `visible_shared_<key>`
- separators are usually part of the same pack flow unless disabled

## Deep Tuning

- `collection_section` repositions the whole pack in Plex sorting
- `use_separator: false` disables separator entries for the pack
- `data` is the rich tuning payload for defaults that support structured input
- `append_data` extends an existing data-driven default instead of replacing it

## Practical Rules

- if the user wants one built-in family with a few toggles, stay in defaults
- if the user wants a builder query the default does not expose, route to a custom collection file
- do not invent `data` keys unless that default page documents them

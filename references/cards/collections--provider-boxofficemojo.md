# BoxOfficeMojo Collections

- Canon: `docs/files/builders/boxofficemojo/overview.md`
- Best for: box-office charts and record-style movie collections

## Reliable Patterns

- `mojo_world`
- `mojo_domestic`
- `mojo_international`
- `mojo_all_time`
- `mojo_never`
- `mojo_record`

## Rules

- movie-only source
- these builders are naturally ranked, so `collection_order: custom` is usually right
- some use `year`, some use `chart`; match the builder's documented input shape

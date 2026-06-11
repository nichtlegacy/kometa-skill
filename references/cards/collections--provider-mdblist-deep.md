# MDBList Deep

- Canon: `docs/files/builders/mdblist/list.md`

## High-Value Patterns

- scalar URL form for one list
- object form with `url`, `limit`, and `sort_by`
- YAML list form for multiple lists

## Practical Rules

- do not cram multiple URLs into one comma-separated string
- prefer object form when the user needs limit or sort control
- MDBList ordering is worth preserving with `collection_order: custom`
- call out freshness drift when the user expects real-time parity with upstream sites

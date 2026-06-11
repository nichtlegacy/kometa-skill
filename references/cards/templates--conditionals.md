# Template Conditionals

- Canon: `docs/files/templates.md`

## Main Controls

- `conditionals`
- `conditions`
- `default`
- `.exists`
- `.not`

## Practical Rules

- each conditional variable gets its own mapping under `conditionals`
- when no `default` exists, the derived variable behaves like an optional variable
- use `.exists: false` when placement or style should change only if a variable was omitted
- do not also declare the same variable under top-level `default` or `optional`

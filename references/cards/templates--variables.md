# Template Variables Deep

- Canon: `docs/files/templates.md`

## Main Controls

- `default`
- `optional`
- `conditionals`
- `move_prefix`

## Hard Rules

- a variable cannot be both `default` and `optional`
- a conditional variable cannot also be declared under `default` or `optional`
- setting a variable to `null` can make it optional per call

## Conditional Matching

- plain key: equals static value or is in the static list
- `.not`: must not equal those values
- `.exists`: tests whether a variable was passed

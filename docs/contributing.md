# Contributing

## Standards

- Keep repo text in English.
- Prefer small, topic-focused examples.
- When docs and examples conflict, fix the example or mark it as non-canonical.
- Preserve upstream attribution for mirrored or derived material.

## Updating upstream knowledge

Run:

```bash
python3 scripts/mirror_kometa_docs.py
python3 scripts/build_reference_index.py
```

Review the diff before committing. Cards and indexes are generated artifacts and should change only when the raw mirror changes or the extraction logic improves.

## Adding community examples

Run:

```bash
python3 scripts/import_community_configs.py
python3 scripts/curate_examples.py
```

Only keep sanitized text-based files in the repo. Do not commit secrets, tokens, or private local paths.

## Validating

Run:

```bash
python3 scripts/build_eval_corpus.py
python3 scripts/validate_repo.py
```


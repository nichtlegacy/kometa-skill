# Kometa Skill Library

A private, example-heavy skill library for generating and reviewing Kometa YAML.

## What this repo contains

- A local mirror of the canonical Kometa docs and schema.
- A normalized reference index and teaching cards.
- Official and community example corpora.
- A smaller gold-snippet set for fast prompt grounding.
- Domain-specific skills for `config.yml`, collections, overlays, metadata, playlists, dynamic collections, and review/debug work.
- Eval prompts, assertions, and fixtures for regression checking.

## Workflow

1. Mirror the upstream docs and schema.
2. Build a normalized reference index and teaching cards.
3. Import community configs and curate compact examples.
4. Generate gold snippets, eval prompts, assertions, and review fixtures.
5. Validate the repo.

## Commands

```bash
python3 scripts/mirror_kometa_docs.py
python3 scripts/build_reference_index.py
python3 scripts/import_community_configs.py
python3 scripts/curate_examples.py
python3 scripts/build_eval_corpus.py
python3 scripts/validate_repo.py
```

## Usage in Codex or Claude

Read [docs/using-in-codex-claude.md](/Users/janlorenz/Syncthing/Coding/[Github]/kometa/docs/using-in-codex-claude.md) for the recommended prompting flow, when to call the router first, and which local example sets to feed into the model.

## Source hierarchy

1. Kometa docs and schema are the canonical source.
2. Official examples come next.
3. Community configs are examples, not truth.

# Architecture

## Goal

Provide a reusable local knowledge pack that helps an agent produce correct Kometa YAML in the right file type and review broken configs with concrete fixes.

## Main parts

- `references/wiki/raw/latest/`: mirrored upstream Markdown and schema files.
- `references/wiki/normalized/`: structured metadata derived from the raw mirror.
- `references/cards/`: compact teaching notes for high-value topics.
- `examples/official/`: curated official examples and schema-backed samples.
- `examples/community/full/`: mirrored full community files with attribution metadata.
- `examples/community/curated/`: compact, single-topic examples derived from the corpus.
- `examples/broken/`: intentionally invalid fixtures for review and repair.
- `skills/`: domain skills plus router.
- `evals/`: prompts and fixture-backed eval cases.

## Data flow

1. `mirror_kometa_docs.py` fetches docs and schema from upstream and records a manifest.
2. `build_reference_index.py` parses Markdown, extracts YAML blocks, classifies pages, and writes normalized records and cards.
3. `import_community_configs.py` mirrors text-based community files and records attribution.
4. `curate_examples.py` selects compact examples from official and community sources.
5. `build_eval_corpus.py` writes prompts and broken review fixtures.
6. `validate_repo.py` checks structural integrity and obvious secret leaks.

## Design rules

- Keep canonical truth separate from examples.
- Keep one topic per curated example where possible.
- Preserve attribution for every external example.
- Prefer deterministic scripts over hand-maintained indexes.


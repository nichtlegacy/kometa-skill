# Kometa Skill Library

Kometa is an automation tool for Plex that manages things like collections, overlays, metadata edits, playlists, asset-driven poster workflows, and reporting through YAML.

This repository is the agent-facing skill library for that world: a compact Kometa knowledge pack for Codex and Claude that generates, reviews, and debugs Kometa YAML from real upstream docs, teaching cards, curated examples, and eval fixtures.

Official Kometa links: [Wiki](https://kometa.wiki/en/latest/) · [Discord](https://kometa.wiki/en/latest/discord/) · [GitHub](https://github.com/Kometa-Team/Kometa)

What this library is good at:

- building `config.yml` for Plex-connected Kometa setups
- generating collection, overlay, metadata, playlist, and dynamic collection files
- handling deeper defaults packs like ratings, streaming, resolution, languages, network, and studio
- handling deeper provider cases across TMDb, Trakt, IMDb, MDBList, Letterboxd, AniDB, AniList, and MAL
- grounding operations, asset workflows, poster clean-art repair, reporting, and log review
- reviewing broken Kometa YAML and routing requests to the correct file type
- grounding answers with smaller gold snippets before falling back to large community configs

When the task is broad or the target file type is unclear, start with [`kometa-router`](skills/kometa-router/SKILL.md).

## Install

For Codex and other supported agents:

```bash
npx skills add nichtlegacy/kometa-skill
```

Install one specific skill from this multi-skill repo:

```bash
npx skills add nichtlegacy/kometa-skill --skill kometa-router
```

Local discovery check while working in this repo:

```bash
npx skills add ./ --list
```

## Recommended Start

Shortest happy path in Codex or Claude:

```text
Use kometa-router.
I want a Kometa config for Movies and TV with overlays and one shared playlist.
```

The router picks the target Kometa file type first, then hands off to the smallest correct domain skill. More prompt patterns live in [docs/using-in-codex-claude.md](docs/using-in-codex-claude.md).

## Skill Map

| Skill | Owns | Use when |
| --- | --- | --- |
| [`kometa-router`](skills/kometa-router/SKILL.md) | file-type routing | request is broad, mixed, or ambiguous |
| [`kometa-config-core`](skills/kometa-config-core/SKILL.md) | `config.yml` | connectors, `libraries`, file wiring, operations, reports |
| [`kometa-defaults`](skills/kometa-defaults/SKILL.md) | `default:` calls | built-in defaults, `template_variables`, per-key toggles |
| [`kometa-custom-collections`](skills/kometa-custom-collections/SKILL.md) | `collections:` files | TMDb, Trakt, IMDb, Plex, Tautulli, Arr collection logic |
| [`kometa-custom-overlays`](skills/kometa-custom-overlays/SKILL.md) | `overlays:` files | text overlays, image overlays, queues, clean-art workflows |
| [`kometa-metadata-files`](skills/kometa-metadata-files/SKILL.md) | `metadata:` files | title, summary, poster, season, episode, album, track edits |
| [`kometa-playlists`](skills/kometa-playlists/SKILL.md) | `playlists:` files | cross-library playlists, user sync, playlist cleanup |
| [`kometa-dynamic-collections`](skills/kometa-dynamic-collections/SKILL.md) | `dynamic_collections:` | fan-out by year, country, network, people, awards |
| [`kometa-debug-review`](skills/kometa-debug-review/SKILL.md) | review flow | broken YAML, wrong file type, bad nesting, missing dependencies |

## Coverage Snapshot

Current repository snapshot:

- 9 packaged skills
- 93 reference cards
- 82 gold snippets
- 20 curated community examples
- 102 eval cases with assertions

High-depth areas right now:

- `config.yml` wiring, operations, reports, and asset-first poster workflows
- built-in defaults packs, especially overlays and file-reference tuning
- collection providers and their edge cases, ordering rules, and dependency caveats
- clean-art overlay repair and log-driven debugging

## What This Repo Contains

- [`skills/`](skills) domain skills plus the router
- `skills/*/agents/openai.yaml` OpenAI-facing package metadata for each skill
- [`references/wiki/raw/latest/`](references/wiki/raw/latest) mirrored Kometa docs and schema snapshots
- [`references/wiki/normalized/`](references/wiki/normalized) machine-friendly extracted page records
- [`references/cards/`](references/cards) compact teaching notes for high-value topics
- [`examples/official/`](examples/official) official examples derived from upstream material
- [`examples/gold/`](examples/gold) smallest high-signal snippets for prompt grounding
- [`examples/community/curated/`](examples/community/curated) compact real-world examples with attribution metadata
- [`examples/community/full/`](examples/community/full) larger mirrored community corpus for deeper study
- [`examples/broken/`](examples/broken) intentionally broken fixtures for review and repair
- [`evals/`](evals) prompts, fixtures, and assertions for regression checks
- [`docs/`](docs) usage, architecture, source policy, and contribution notes
- [`skills.sh.json`](skills.sh.json) repository grouping metadata for `skills.sh`
- [`LICENSE`](LICENSE) root license for the public release

## Repository Layout

```text
skills/
  kometa-router/
    agents/openai.yaml
  kometa-config-core/
    agents/openai.yaml
  kometa-defaults/
    agents/openai.yaml
  kometa-custom-collections/
    agents/openai.yaml
  kometa-custom-overlays/
    agents/openai.yaml
  kometa-metadata-files/
    agents/openai.yaml
  kometa-playlists/
    agents/openai.yaml
  kometa-dynamic-collections/
    agents/openai.yaml
  kometa-debug-review/
    agents/openai.yaml
references/
  wiki/raw/latest/
  wiki/normalized/
  cards/
examples/
  official/
  gold/
  community/curated/
  community/full/
  broken/
evals/
docs/
scripts/
skills.sh.json
LICENSE
```

## Data Flow

```mermaid
flowchart LR
  A["Kometa docs + schema"] --> B["mirror_kometa_docs.py"]
  C["Community-Configs"] --> D["import_community_configs.py"]
  B --> E["references/wiki/raw/latest"]
  E --> F["build_reference_index.py"]
  F --> G["references/wiki/normalized"]
  F --> H["references/cards"]
  D --> I["examples/community/full"]
  E --> J["curate_examples.py"]
  I --> J
  J --> K["examples/official"]
  J --> L["examples/community/curated"]
  J --> M["examples/gold"]
  H --> N["build_eval_corpus.py"]
  L --> N
  M --> N
  N --> O["evals/"]
  H --> P["skills/kometa-*"]
  M --> P
  L --> P
```

## Grounding Order

Best prompt grounding order for real work:

1. Relevant files from [`references/cards/`](references/cards)
2. One or two snippets from [`examples/gold/`](examples/gold)
3. If needed, one compact file from [`examples/community/curated/`](examples/community/curated)
4. Only then a larger source from [`examples/community/full/`](examples/community/full)

If the model starts inventing large files from scratch, stop and give it one card plus one gold snippet first.

## Deep Coverage Themes

This repo is intentionally broad, but not flat. The strongest coverage today is around:

- collection authoring depth
  - provider-specific builder behavior
  - ordering and ranking constraints
  - templates, item updates, Arr flows, text-file builders, and smart-label patterns
- overlay and poster workflows
  - default packs and custom overlays
  - asset-first clean-art guidance
  - repair patterns for overlay label removal and already-overlaid posters
- config and review workflows
  - operations blocks
  - report controls and missing-item reporting
  - runtime log interpretation mapped back to the smallest real fix

## Local Maintenance

Full refresh pipeline:

```bash
python3 scripts/mirror_kometa_docs.py
python3 scripts/build_reference_index.py
python3 scripts/import_community_configs.py
python3 scripts/curate_examples.py
python3 scripts/build_eval_corpus.py
python3 scripts/validate_repo.py
```

Validation only:

```bash
python3 scripts/validate_repo.py
```

Expected result: `Validation passed`.

Notes:

- `mirror_kometa_docs.py` and `import_community_configs.py` need outbound GitHub access
- `validate_repo.py` checks required skill files, mirror manifests, normalized index integrity, metadata sidecars, eval structure, obvious secret leaks, and skill length budgets

## Source Hierarchy

Repository truth follows this order:

1. Kometa docs and schema
2. Official examples in the Kometa repo
3. Community configs
4. Local teaching cards and curated examples

Community configs are coverage material, not canonical truth. More detail lives in [docs/source-policy.md](docs/source-policy.md).

## Docs

- [Using this library in Codex or Claude](docs/using-in-codex-claude.md)
- [Architecture](docs/architecture.md)
- [Source policy](docs/source-policy.md)
- [Contributing](docs/contributing.md)

from __future__ import annotations

import json
import re
from pathlib import Path

from _common import CARDS_ROOT, NORMALIZED_ROOT, RAW_LATEST, ensure_dir, fenced_blocks, list_files, markdown_title, relative_to_repo, safe_read_text, write_json, write_text

TOPIC_MAP = {
    "docs/config": "config",
    "docs/defaults": "defaults",
    "docs/files/collections.md": "collections",
    "docs/files/metadata.md": "metadata",
    "docs/files/overlays.md": "overlays",
    "docs/files/playlists.md": "playlists",
    "docs/files/dynamic.md": "dynamic",
    "docs/files/templates.md": "templates",
    "docs/files/filters.md": "filters",
    "docs/files/item_updates.md": "operations",
    "docs/files/updates.md": "operations",
    "docs/files/settings.md": "settings",
    "docs/kometa/yaml.md": "yaml",
    "docs/kometa/logs.md": "debug",
    "docs/kometa/faqs.md": "debug",
}

FILE_TYPE_PATTERNS = {
    "config.yml": re.compile(r"\bconfig\.yml\b", re.IGNORECASE),
    "collection file": re.compile(r"\bcollection(s)?\b", re.IGNORECASE),
    "metadata file": re.compile(r"\bmetadata\b", re.IGNORECASE),
    "overlay file": re.compile(r"\boverlay(s)?\b", re.IGNORECASE),
    "playlist file": re.compile(r"\bplaylist(s)?\b", re.IGNORECASE),
    "dynamic collection file": re.compile(r"\bdynamic\b", re.IGNORECASE),
}

CARD_TARGETS = {
    "docs/config/overview.md",
    "docs/config/files.md",
    "docs/config/file_types.md",
    "docs/config/libraries.md",
    "docs/config/playlists.md",
    "docs/config/settings.md",
    "docs/config/schedule.md",
    "docs/files/overview.md",
    "docs/files/collections.md",
    "docs/files/metadata.md",
    "docs/files/overlays.md",
    "docs/files/playlists.md",
    "docs/files/dynamic.md",
    "docs/files/templates.md",
    "docs/files/filters.md",
    "docs/files/item_updates.md",
    "docs/files/updates.md",
    "docs/defaults/guide.md",
    "docs/defaults/collections.md",
    "docs/defaults/overlays.md",
    "docs/defaults/overlay_variables.md",
    "docs/defaults/overlay_text_variables.md",
    "docs/defaults/playlist.md",
    "docs/kometa/yaml.md",
}

CUSTOM_CARD_CONTENT = {
    "collections--core.md": """# Collection Core

- Scope: standalone `collections:` files only
- Canon: `docs/files/collections.md`, `docs/files/settings.md`, `docs/files/filters.md`

## File Boundary

- Belongs here: `collections:`, collection-local `templates`, builders, `filters`, definition settings, collection operations
- Does not belong here: root `libraries:`, Plex/TMDb/Trakt connector auth, playlist-only YAML, metadata edits
- If the user asks for `config.yml`, reference the collection file from `collection_files:` instead of pasting collection bodies into config

## Reliable Shape

```yaml
collections:
  Example Name:
    builder_key: builder_value
    filters:
      field: value
    sync_mode: sync
    collection_order: custom
```

## Key Definition Settings

- `sync_mode`: usually `sync` for external ranked lists, `append` for additive curation
- `collection_order`: use `custom` when upstream order matters; use `alpha` or Plex sort options when local order should win
- `schedule`: collection-level run schedule; default is `daily`
- `smart_label`: turns third-party builder results into a Plex smart collection
- `build_collection: false`: valid for operations-only or Arr workflows
- `delete_not_scheduled`: useful with seasonal or rotating collections

## Gotchas

- `filters` do nothing without at least one builder
- `collection_order: custom.asc` or `custom.desc` only works when the collection has a single builder
- `schedule` on collection files is valid; overlays are the file type that cannot be scheduled individually
""",
    "collections--ordering.md": """# Collection Ordering

- Canon: `docs/files/updates.md`, `docs/files/settings.md`, `docs/files/builders/plex/sort-options.md`, `docs/config/schedule.md`

## Use The Right Lever

- Builder `sort_by`: controls how a builder query returns items
- `collection_order`: controls how Plex orders items inside the collection
- `sort_title`: controls where the collection itself sits in the library
- `schedule`: controls when the definition runs, not when Kometa starts

## Practical Rules

- Use `collection_order: custom` when TMDb/Trakt/IMDb/Tautulli rank already matters
- Use Plex sort options like `release.desc`, `audience_rating.desc`, or `title.asc` when local Plex order should decide
- Use `sort_title: +...` to promote a collection, `sort_title: ~...` to demote it
- Use `smart_label.sort_by` when you want a smart collection backed by a third-party builder

## Constraints

- `custom.asc` and `custom.desc` require a single builder
- Smart collections cannot use classic custom builder order the same way manual collections can
- If you need file-level scheduling, do that in the `collection_files` block in `config.yml`; if you need collection-level scheduling, do it inside the collection entry

## Good Defaults

```yaml
collection_order: custom
sync_mode: sync
sort_title: +10_My Ranked Collection
```
""",
    "collections--provider-tmdb.md": """# TMDb Collections

- Canon: `docs/files/builders/tmdb/overview.md`, `docs/files/builders/tmdb/discover/movie.md`
- Best for: discover-style curation, charts, companies, keywords, networks, people, region-aware movie/show pulls

## Choose TMDb When

- user wants discover filters such as genre, vote thresholds, dates, keywords, companies, language, region
- user wants chart-like collections such as trending, popular, top rated, upcoming
- user has movie/show IDs, collection IDs, company IDs, keyword IDs, or person IDs

## Reliable Patterns

- `tmdb_discover`: most flexible builder, supports `sort_by`, release windows, votes, providers, countries, languages
- `tmdb_list`: best when the user already has a TMDb list URL or list ID
- `tmdb_collection`: franchise / saga style movie collections
- `tmdb_company`, `tmdb_keyword`, `tmdb_network`: clean for brand, topic, or network-based collections

## Rules

- `sync_mode: sync` plus `collection_order: custom` is usually right for TMDb charts and discover queries
- Discover uses its own `sort_by`; keep it inside `tmdb_discover`
- Commas inside supported discover filters mean AND, pipes mean OR
- `tmdb_region` is a definition setting for some TMDb charts; `region` inside `tmdb_discover` filters discover output
""",
    "collections--provider-trakt.md": """# Trakt Collections

- Canon: `docs/files/builders/trakt/overview.md`, `docs/files/builders/trakt/list.md`, `docs/files/settings.md`
- Best for: user-curated lists, personal recommendations, public charts, community ranking flows

## Choose Trakt When

- user already has a Trakt list URL
- user wants Trakt charts, box office, or recommendation-based pulls
- user wants private lists and already has Trakt auth configured

## Reliable Patterns

- `trakt_list`: strongest default for named public or private lists
- `trakt_list_details`: same as list, but also imports collection description from the first list
- `trakt_chart`: use for chart-based ranking flows
- `trakt_recommendations`: personalized, so call out auth dependency

## Rules

- Trakt config is required for all Trakt builders
- Use normal browser list URLs, not Trakt share URLs
- `collection_order: custom` usually fits best because list order matters
- `smart_label` is a good match when the user wants a smart Plex collection from a third-party list
""",
    "collections--provider-imdb.md": """# IMDb Collections

- Canon: `docs/files/builders/imdb/overview.md`, `docs/files/builders/imdb/search.md`
- Best for: advanced search logic, awards, keywords, interests, chart pulls, watchlists

## Choose IMDb When

- user wants keyword-heavy or awards-heavy search logic
- user wants chart collections like IMDb Top 250
- user has IMDb list IDs, watchlists, title IDs, person IDs, or search requirements

## Reliable Patterns

- `imdb_search`: deepest builder for genre, interests, event, keyword, cast, votes, rating, runtime, date windows
- `imdb_chart`: canonical for IMDb charts
- `imdb_list`: when the user already has a list ID or list URL
- `imdb_watchlist`: user-specific watchlist workflows

## Rules

- Recommend manual verification on IMDb search pages when the query is complex
- `sync_mode: sync` plus `collection_order: custom` is the safe default for ranked IMDb result sets
- Use IMDb IDs or exact option values when possible; free-text guesses are weaker than explicit IDs
""",
    "collections--provider-plex.md": """# Plex Local Collections

- Canon: `docs/files/builders/plex/overview.md`, `docs/files/builders/plex/search.md`, `docs/files/builders/plex/sort-options.md`, `docs/files/filters.md`
- Best for: local-library curation, smart collections, fast filters, unwatched/recent/rating-driven slices

## Choose Plex When

- collection should depend only on what already exists in Plex
- user wants smart collections that self-update without re-running third-party lookups
- user wants nested `any` / `all` local rules or multi-sort ordering

## Reliable Patterns

- `smart_filter`: best default for auto-updating smart collections
- `plex_search`: best for manual collections or advanced local search logic with `any` / `all`
- `plex_all: true` plus `filters`: good when you need whole-library filtering
- `plex_collectionless`: special case for visibility workflows

## Rules

- `any` or `all` must be the base of `plex_search`
- `sort_by` stays inside the Plex builder block
- Use lists for multi-sort like `year.desc` then `audience_rating.desc`
- `builder_level` is required for season, episode, album, or track collections
""",
    "collections--provider-tautulli.md": """# Tautulli Collections

- Canon: `docs/files/builders/tautulli/overview.md`, `docs/files/builders/tautulli/popular.md`
- Best for: popularity and watch-history-driven collections from actual Plex usage

## Choose Tautulli When

- user wants most watched or most popular collections based on real server activity
- user wants time-windowed popularity like 30-day or 90-day usage

## Reliable Patterns

- `tautulli_popular`: popularity across users / plays
- `tautulli_watched`: most watched items

## Rules

- Tautulli config is required
- `list_days` and `list_size` are the main knobs
- `sync_mode: sync` plus `collection_order: custom` usually fits because these lists are ranked and moving
- Tautulli can be combined with another builder, but say clearly when ranking source order stops being the only signal
""",
}


def classify_topic(relative_path: str) -> str:
    if relative_path.startswith("docs/files/builders/"):
        return "builders"
    for candidate, topic in TOPIC_MAP.items():
        if relative_path == candidate or relative_path.startswith(candidate + "/"):
            return topic
    if relative_path.startswith("docs/config/"):
        return "config"
    if relative_path.startswith("docs/defaults/"):
        return "defaults"
    if relative_path.startswith("docs/files/"):
        return "collections"
    if relative_path.startswith("docs/kometa/guides/"):
        return "debug" if "logs" in relative_path else "yaml"
    return "config"


def detect_subtopics(relative_path: str, text: str) -> list[str]:
    subtopics = []
    for part in Path(relative_path).parts:
        if part not in {"docs", "kometa", "config", "defaults", "files"} and part.endswith(".md") is False:
            subtopics.append(part)
    if "template_variables" in text:
        subtopics.append("template-variables")
    if "plex_search" in text:
        subtopics.append("plex-search")
    return sorted(dict.fromkeys(subtopics))


def detect_file_types(text: str) -> list[str]:
    hits = []
    for name, pattern in FILE_TYPE_PATTERNS.items():
        if pattern.search(text):
            hits.append(name)
    return hits


def detect_builder_names(relative_path: str, text: str) -> list[str]:
    names = set()
    if relative_path.startswith("docs/files/builders/"):
        names.add(Path(relative_path).stem)
    for match in re.finditer(r"\b([a-z0-9_]+)\s*:", text):
        key = match.group(1)
        if key.endswith(("_list", "_search", "_collection", "_builder")):
            names.add(key)
    for match in re.finditer(r"`([a-z0-9_]+)`", text):
        key = match.group(1)
        if "_" in key and key not in {"template_variables", "collection_files", "metadata_files"}:
            names.add(key)
    return sorted(names)


def detect_cross_refs(text: str) -> list[str]:
    refs = sorted(set(re.findall(r"\[[^\]]+\]\(([^)]+)\)", text)))
    return refs


def detect_gotchas(text: str) -> list[str]:
    gotchas = []
    for line in text.splitlines():
        cleaned = line.strip()
        if cleaned.startswith(("!!! warning", "!!! note", "!!! danger", "WARNING:", "Important")):
            gotchas.append(cleaned)
    return gotchas[:8]


def page_record(path: Path) -> dict:
    relative_path = path.relative_to(RAW_LATEST).as_posix()
    text = safe_read_text(path)
    title = markdown_title(text)
    yaml_blocks = fenced_blocks(text, "yaml")
    return {
        "source_path": relative_path,
        "source_url": f"https://github.com/Kometa-Team/Kometa/blob/master/{relative_path}",
        "title": title,
        "topic": classify_topic(relative_path),
        "subtopics": detect_subtopics(relative_path, text),
        "file_types": detect_file_types(text),
        "builder_names": detect_builder_names(relative_path, text),
        "yaml_blocks": yaml_blocks,
        "template_variables": sorted(set(re.findall(r"\btemplate_variables\b|\b[a-z_]+_offset\b|\b[a-z_]+_align\b", text))),
        "cross_refs": detect_cross_refs(text),
        "gotchas": detect_gotchas(text),
        "example_refs": [],
    }


def write_card(record: dict) -> None:
    slug = record["source_path"].replace("docs/", "").replace("/", "--").replace(".md", "")
    output = CARDS_ROOT / f"{slug}.md"
    lines = [
        f"# {record['title']}",
        "",
        f"- Topic: `{record['topic']}`",
        f"- Source: `{record['source_path']}`",
        f"- File types: {', '.join(record['file_types']) or 'none detected'}",
        f"- YAML blocks: {len(record['yaml_blocks'])}",
    ]
    if record["builder_names"]:
        lines.append(f"- Builder names: {', '.join(record['builder_names'][:12])}")
    if record["template_variables"]:
        lines.append(f"- Template variables: {', '.join(record['template_variables'][:12])}")
    if record["gotchas"]:
        lines.extend(["", "## Gotchas"] + [f"- {gotcha}" for gotcha in record["gotchas"][:5]])
    write_text(output, "\n".join(lines) + "\n")


def main() -> None:
    ensure_dir(NORMALIZED_ROOT / "pages")
    ensure_dir(CARDS_ROOT)
    for stale in CARDS_ROOT.glob("*.md"):
        stale.unlink()
    markdown_files = list_files(RAW_LATEST / "docs", suffixes={".md"})
    records = []

    for path in markdown_files:
        record = page_record(path)
        records.append(record)
        slug = record["source_path"].replace("/", "__").replace(".md", ".json")
        write_json(NORMALIZED_ROOT / "pages" / slug, record)
        if record["source_path"] in CARD_TARGETS or record["source_path"].startswith("docs/kometa/guides/"):
            write_card(record)

    for filename, content in CUSTOM_CARD_CONTENT.items():
        write_text(CARDS_ROOT / filename, content)

    schema_manifest = {}
    for filename in ["config-schema.json", "kitchen_sink_config.yml", "prototype_config.yml"]:
        source = RAW_LATEST / "json-schema" / filename
        if source.exists():
            schema_manifest[filename] = {
                "path": relative_to_repo(source),
                "size": source.stat().st_size,
            }

    index = {
        "generated_at": json.loads((RAW_LATEST / "manifest.json").read_text(encoding="utf-8"))["fetched_at"],
        "page_count": len(records),
        "pages": records,
        "schema_files": schema_manifest,
    }
    write_json(NORMALIZED_ROOT / "index.json", index)
    print(f"Indexed {len(records)} pages into {NORMALIZED_ROOT}")


if __name__ == "__main__":
    main()

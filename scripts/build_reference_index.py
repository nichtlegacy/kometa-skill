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

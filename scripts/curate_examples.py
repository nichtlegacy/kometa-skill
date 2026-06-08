from __future__ import annotations

import json
import re
from pathlib import Path

from _common import COMMUNITY_CURATED_ROOT, COMMUNITY_FULL_ROOT, OFFICIAL_EXAMPLES_ROOT, RAW_LATEST, ensure_dir, list_files, safe_read_text, slugify, write_json, write_text

OFFICIAL_SAMPLES = [
    {
        "name": "official-minimal-config",
        "source": "json-schema/prototype_config.yml",
        "tags": ["config-minimal", "library-wiring"],
        "kind": "official",
    },
    {
        "name": "official-kitchen-sink-config",
        "source": "json-schema/kitchen_sink_config.yml",
        "tags": ["config-minimal", "library-wiring"],
        "kind": "official",
    },
]

COMMUNITY_TAG_PATTERNS = {
    "default-overlay": [r"default:\s*[A-Za-z0-9_-]+"],
    "custom-text-overlay": [r"\bname:\s*text\(", r"\boverlays:\b"],
    "custom-image-overlay": [r"\bimage:\b", r"\boverlays:\b"],
    "resolution-overlay": [r"default:\s*resolution", r"resolution"],
    "audio-overlay": [r"default:\s*audio", r"audio_codec"],
    "tmdb-builder": [r"\btmdb_", r"\btmdb_"],
    "trakt-builder": [r"\btrakt_", r"\btrakt_"],
    "imdb-builder": [r"\bimdb_", r"\bimdb_"],
    "plex-search-builder": [r"\bplex_search\b"],
    "dynamic-collection": [r"\bdynamic_collections:\b", r"\btemplate:\b"],
    "metadata-match-edit": [r"\bmetadata:\b", r"\bmatch:\b"],
    "playlist-cross-library": [r"\bplaylists:\b"],
    "library-wiring": [r"\bcollection_files:\b", r"\boverlay_files:\b"],
}

MANUAL_CURATIONS = [
    {
        "source": "0x5f3/_config.yml",
        "name": "0x5f3-library-wiring",
        "tags": ["config-minimal", "library-wiring"],
        "line_count": 140,
    },
    {
        "source": "Adam-Pope/Movies/overlay_years.yml",
        "name": "adam-pope-year-overlay",
        "tags": ["custom-text-overlay"],
        "line_count": 40,
    },
    {
        "source": "Adam-Pope/Movies/regions.yml",
        "name": "adam-pope-region-dynamic",
        "tags": ["dynamic-collection"],
        "line_count": 140,
    },
    {
        "source": "BSM-Elf/config_with_full_overlays.yml",
        "name": "bsm-elf-default-overlays-config",
        "tags": ["default-overlay", "resolution-overlay", "audio-overlay", "library-wiring"],
        "line_count": 150,
    },
    {
        "source": "Buzzie/Movies/config/collections/Trakt.yml",
        "name": "buzzie-trakt-collections",
        "tags": ["trakt-builder"],
        "line_count": 80,
    },
    {
        "source": "Draper/Anime/Charts.yml",
        "name": "draper-anime-charts",
        "tags": ["template-driven", "chart-builder"],
        "line_count": 70,
    },
    {
        "source": "Draper/Metadata/Seasons.yml",
        "name": "draper-season-metadata",
        "tags": ["metadata-match-edit"],
        "line_count": 80,
    },
    {
        "source": "Aldfeu/French.yml",
        "name": "aldfeu-french-discover",
        "tags": ["tmdb-builder", "imdb-builder"],
        "line_count": 100,
    },
    {
        "source": "David-CB/Movies-LGBT.yml",
        "name": "david-cb-lgbt-collections",
        "tags": ["imdb-builder", "metadata-match-edit"],
        "line_count": 100,
    },
    {
        "source": "charles15/playlists.yml",
        "name": "charles15-cross-library-playlists",
        "tags": ["playlist-cross-library"],
        "line_count": 80,
    },
    {
        "source": "Magic815/resolution.yml",
        "name": "magic815-resolution-overlay",
        "tags": ["resolution-overlay", "custom-image-overlay"],
        "line_count": 170,
    },
    {
        "source": "NoahNL/Playlist.yml",
        "name": "noahnl-playlist-stack",
        "tags": ["playlist-cross-library"],
        "line_count": 120,
    },
    {
        "source": "bison529/p.plex.yml",
        "name": "bison529-plex-popular",
        "tags": ["plex-search-builder", "tautulli-builder"],
        "line_count": 40,
    },
    {
        "source": "ICHIMOKU/MoviesOverlays.yml",
        "name": "ichimoku-movie-overlays",
        "tags": ["custom-image-overlay", "plex-search-builder"],
        "line_count": 120,
    },
    {
        "source": "bullmoose20/config.yml",
        "name": "bullmoose20-defaults-heavy-config",
        "tags": ["library-wiring", "default-overlay"],
        "line_count": 180,
    },
    {
        "source": "Geurtswebdesign/year.yml",
        "name": "geurtswebdesign-year-chart",
        "tags": ["trakt-builder", "template-driven"],
        "line_count": 80,
    },
    {
        "source": "Hiren-Z/Movies - Genre.yml",
        "name": "hiren-z-genre-collections",
        "tags": ["tmdb-builder"],
        "line_count": 80,
    },
    {
        "source": "Kromo/Seasons.yml",
        "name": "kromo-season-collections",
        "tags": ["template-driven", "metadata-match-edit"],
        "line_count": 140,
    },
    {
        "source": "NickFlix/Holiday Collections.yml",
        "name": "nickflix-holiday-collections",
        "tags": ["trakt-builder", "holiday-collections"],
        "line_count": 100,
    },
    {
        "source": "SiskoUrso/Movies/Metadata.yml",
        "name": "siskourso-movie-metadata-posters",
        "tags": ["metadata-match-edit"],
        "line_count": 120,
    },
]


def clear_existing_outputs(root: Path) -> None:
    if not root.exists():
        return
    for path in root.rglob("*"):
        if path.is_file():
            path.unlink()


def write_official_examples() -> list[dict]:
    created = []
    ensure_dir(OFFICIAL_EXAMPLES_ROOT)
    for sample in OFFICIAL_SAMPLES:
        source = RAW_LATEST / sample["source"]
        if not source.exists():
            continue
        dest = OFFICIAL_EXAMPLES_ROOT / f"{sample['name']}{source.suffix}"
        content = safe_read_text(source)
        write_text(dest, content)
        metadata = {
            "kind": sample["kind"],
            "name": sample["name"],
            "source_path": sample["source"],
            "source_url": f"https://github.com/Kometa-Team/Kometa/blob/master/{sample['source']}",
            "tags": sample["tags"],
        }
        write_json(dest.with_suffix(dest.suffix + ".meta.json"), metadata)
        created.append(metadata)
    return created


def slice_lines(text: str, line_count: int) -> str:
    return "\n".join(text.splitlines()[:line_count]).rstrip() + "\n"


def write_manual_curations() -> list[dict]:
    created = []
    ensure_dir(COMMUNITY_CURATED_ROOT)
    for spec in MANUAL_CURATIONS:
        source = COMMUNITY_FULL_ROOT / spec["source"]
        if not source.exists():
            continue
        meta = metadata_for_source(source)
        content = slice_lines(safe_read_text(source), spec["line_count"])
        dest = COMMUNITY_CURATED_ROOT / f"{spec['name']}{source.suffix}"
        write_text(dest, content)
        record = {
            "kind": "community-curated",
            "name": spec["name"],
            "author": meta["author"],
            "source_path": meta["upstream_path"],
            "source_url": meta["upstream_url"],
            "tags": spec["tags"],
            "derived_from": str(source.relative_to(COMMUNITY_FULL_ROOT)),
        }
        write_json(dest.with_suffix(dest.suffix + ".meta.json"), record)
        created.append(record)
    return created


def pick_snippet(text: str, tag: str) -> str:
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if any(re.search(pattern, line, re.IGNORECASE) for pattern in COMMUNITY_TAG_PATTERNS[tag]):
            start = max(0, index - 8)
            end = min(len(lines), index + 28)
            snippet = "\n".join(lines[start:end]).strip()
            if snippet:
                return snippet + "\n"
    return "\n".join(lines[: min(len(lines), 40)]).strip() + "\n"


def source_files() -> list[Path]:
    files = []
    for path in list_files(COMMUNITY_FULL_ROOT, suffixes={".yml", ".yaml"}):
        if path.name.endswith(".meta.json"):
            continue
        if path.name == "manifest.json":
            continue
        files.append(path)
    return files


def metadata_for_source(source: Path) -> dict:
    meta_path = source.with_suffix(source.suffix + ".meta.json")
    return json.loads(meta_path.read_text(encoding="utf-8"))


def create_community_examples() -> list[dict]:
    ensure_dir(COMMUNITY_CURATED_ROOT)
    created = []
    used_authors: set[str] = set()
    topic_counts = {tag: 0 for tag in COMMUNITY_TAG_PATTERNS}

    for source in source_files():
        meta = metadata_for_source(source)
        text = safe_read_text(source)
        matches = [
            tag for tag, patterns in COMMUNITY_TAG_PATTERNS.items()
            if any(re.search(pattern, text, re.IGNORECASE) for pattern in patterns)
        ]
        if not matches:
            continue
        for tag in matches:
            if topic_counts[tag] >= 2:
                continue
            author = meta["author"]
            if len(used_authors) < 8 or author in used_authors:
                snippet = pick_snippet(text, tag)
                name = f"{slugify(author)}-{slugify(tag)}-{topic_counts[tag] + 1}"
                dest = COMMUNITY_CURATED_ROOT / f"{name}{source.suffix}"
                write_text(dest, snippet)
                record = {
                    "kind": "community-curated",
                    "name": name,
                    "author": author,
                    "source_path": meta["upstream_path"],
                    "source_url": meta["upstream_url"],
                    "tags": [tag],
                    "derived_from": str(source.relative_to(COMMUNITY_FULL_ROOT)),
                }
                write_json(dest.with_suffix(dest.suffix + ".meta.json"), record)
                created.append(record)
                topic_counts[tag] += 1
                used_authors.add(author)
            if len(created) >= 20 and len(used_authors) >= 8:
                return created
    return created


def main() -> None:
    clear_existing_outputs(OFFICIAL_EXAMPLES_ROOT)
    clear_existing_outputs(COMMUNITY_CURATED_ROOT)
    official = write_official_examples()
    community = write_manual_curations()
    seen_names = {entry["name"] for entry in community}
    if len(community) < 20 or len({entry["author"] for entry in community}) < 8:
        for entry in create_community_examples():
            if entry["name"] in seen_names:
                continue
            community.append(entry)
            seen_names.add(entry["name"])
    manifest = {
        "official_examples": len(official),
        "community_curated_examples": len(community),
        "community_authors": sorted({entry["author"] for entry in community}),
        "community_topics": sorted({tag for entry in community for tag in entry["tags"]}),
    }
    write_json(COMMUNITY_CURATED_ROOT / "manifest.json", manifest)
    print(
        f"Created {len(official)} official examples and {len(community)} community curated examples"
    )


if __name__ == "__main__":
    main()

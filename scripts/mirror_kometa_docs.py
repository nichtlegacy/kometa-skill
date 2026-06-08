from __future__ import annotations

from pathlib import Path

from _common import RAW_LATEST, ensure_dir, github_branch_head, github_tree, now_iso, print_info, raw_github_url, write_json, write_text, http_get_text

OWNER = "Kometa-Team"
REPO = "Kometa"
BRANCH = "master"

DOC_PREFIXES = [
    "docs/config/",
    "docs/files/",
    "docs/defaults/",
    "docs/kometa/",
]

EXTRA_FILES = {
    "mkdocs.yml",
    "json-schema/config-schema.json",
    "json-schema/kitchen_sink_config.yml",
    "json-schema/prototype_config.yml",
}


def should_mirror(path: str) -> bool:
    if path in EXTRA_FILES:
        return True
    if any(path.startswith(prefix) for prefix in DOC_PREFIXES):
        return path.endswith(".md") or path.endswith(".json")
    return False


def output_path(raw_root: Path, source_path: str) -> Path:
    return raw_root / source_path


def main() -> None:
    ensure_dir(RAW_LATEST)
    head_sha = github_branch_head(OWNER, REPO, BRANCH)
    tree = github_tree(OWNER, REPO, head_sha)
    mirrored = []

    for node in tree:
        if node["type"] != "blob":
            continue
        source_path = node["path"]
        if not should_mirror(source_path):
            continue
        url = raw_github_url(OWNER, REPO, head_sha, source_path)
        print_info(f"mirror {source_path}")
        text = http_get_text(url)
        dest = output_path(RAW_LATEST, source_path)
        write_text(dest, text)
        mirrored.append(
            {
                "source_path": source_path,
                "destination_path": dest.relative_to(RAW_LATEST).as_posix(),
                "source_url": url,
                "size": len(text),
            }
        )

    manifest = {
        "upstream": {"owner": OWNER, "repo": REPO, "branch": BRANCH, "commit_sha": head_sha},
        "fetched_at": now_iso(),
        "file_count": len(mirrored),
        "files": mirrored,
    }
    write_json(RAW_LATEST / "manifest.json", manifest)
    print(f"Mirrored {len(mirrored)} files into {RAW_LATEST}")


if __name__ == "__main__":
    main()


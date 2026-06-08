from __future__ import annotations

from collections import Counter
import urllib.error

from _common import COMMUNITY_FULL_ROOT, ensure_dir, github_branch_head, github_tree, is_text_like, now_iso, print_info, raw_github_url, write_json, write_text, http_get_text

OWNER = "Kometa-Team"
REPO = "Community-Configs"
BRANCH = "master"


def guessed_role(path: str) -> str:
    lower = path.lower()
    if lower.endswith("config.yml") or lower.endswith("config_with_full_overlays.yml") or lower.endswith("config_with_only_tv_overlays.yml"):
        return "config"
    if "overlay" in lower:
        return "overlay"
    if "playlist" in lower:
        return "playlist"
    if "metadata" in lower:
        return "metadata"
    if "collection" in lower or "collections" in lower:
        return "collection"
    return "other"


def top_level_author(path: str) -> str | None:
    parts = path.split("/")
    if len(parts) < 2:
        return None
    return parts[0]


def main() -> None:
    ensure_dir(COMMUNITY_FULL_ROOT)
    head_sha = github_branch_head(OWNER, REPO, BRANCH)
    tree = github_tree(OWNER, REPO, head_sha)
    mirrored = []
    role_counter = Counter()
    author_counter = Counter()
    errors = []

    for node in tree:
        if node["type"] != "blob":
            continue
        source_path = node["path"]
        if source_path.startswith(".github/"):
            continue
        if source_path == ".gitignore":
            continue
        if not is_text_like(source_path):
            continue
        author = top_level_author(source_path)
        if author is None:
            continue
        role = guessed_role(source_path)
        author_counter[author] += 1
        role_counter[role] += 1
        url = raw_github_url(OWNER, REPO, head_sha, source_path)
        dest = COMMUNITY_FULL_ROOT / source_path
        meta_path = dest.with_suffix(dest.suffix + ".meta.json")
        metadata = {
            "upstream_repo": f"{OWNER}/{REPO}",
            "upstream_branch": BRANCH,
            "upstream_commit_sha": head_sha,
            "upstream_path": source_path,
            "upstream_url": url,
            "author": author,
            "role": role,
            "mirrored_at": now_iso(),
        }
        if not dest.exists():
            print_info(f"mirror {source_path}")
            try:
                text = http_get_text(url)
            except Exception as exc:  # noqa: BLE001
                errors.append({"source_path": source_path, "error": str(exc)})
                print_info(f"error {source_path}: {exc}")
                continue
            write_text(dest, text)
        else:
            print_info(f"skip {source_path}")
        write_json(meta_path, metadata)
        mirrored.append(metadata)

    manifest = {
        "upstream": {"owner": OWNER, "repo": REPO, "branch": BRANCH, "commit_sha": head_sha},
        "mirrored_at": now_iso(),
        "file_count": len(mirrored),
        "author_count": len(author_counter),
        "error_count": len(errors),
        "roles": dict(sorted(role_counter.items())),
        "authors": dict(sorted(author_counter.items())),
        "files": mirrored,
        "errors": errors[:200],
    }
    write_json(COMMUNITY_FULL_ROOT / "manifest.json", manifest)
    print(f"Imported {len(mirrored)} text files from {len(author_counter)} authors with {len(errors)} fetch errors")


if __name__ == "__main__":
    main()

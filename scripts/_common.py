from __future__ import annotations

import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

REPO_ROOT = Path(__file__).resolve().parent.parent
RAW_LATEST = REPO_ROOT / "references" / "wiki" / "raw" / "latest"
NORMALIZED_ROOT = REPO_ROOT / "references" / "wiki" / "normalized"
CARDS_ROOT = REPO_ROOT / "references" / "cards"
OFFICIAL_EXAMPLES_ROOT = REPO_ROOT / "examples" / "official"
COMMUNITY_FULL_ROOT = REPO_ROOT / "examples" / "community" / "full"
COMMUNITY_CURATED_ROOT = REPO_ROOT / "examples" / "community" / "curated"
GOLD_EXAMPLES_ROOT = REPO_ROOT / "examples" / "gold"
BROKEN_ROOT = REPO_ROOT / "examples" / "broken"
EVALS_ROOT = REPO_ROOT / "evals"
SKILLS_ROOT = REPO_ROOT / "skills"

RAW_GITHUB_BASE = "https://raw.githubusercontent.com"
API_GITHUB_BASE = "https://api.github.com"

TEXT_EXTENSIONS = {
    ".md",
    ".txt",
    ".yml",
    ".yaml",
    ".json",
    ".cfg",
    ".ini",
    ".py",
    ".sh",
}

SECRET_PATTERNS = [
    re.compile(r"(?i)^(token|apikey|client_secret|access_token|refresh_token):[ \t]*['\"]?([A-Za-z0-9_\-]{8,})"),
    re.compile(r"(?i)^url:[ \t]*https?://[^ \n]*:[^ \n]*@"),
]


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def write_text(path: Path, content: str) -> None:
    ensure_dir(path.parent)
    path.write_text(content, encoding="utf-8")


def write_json(path: Path, payload: object) -> None:
    ensure_dir(path.parent)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def read_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def http_get_json(url: str) -> object:
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "kometa-skill-library",
        },
    )
    with urllib.request.urlopen(request) as response:
        return json.load(response)


def http_get_text(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": "kometa-skill-library"})
    with urllib.request.urlopen(request) as response:
        payload = response.read()
        charset = response.headers.get_content_charset()
        candidates = [charset] if charset else []
        candidates.extend(["utf-8", "latin-1"])
        for candidate in candidates:
            if not candidate:
                continue
            try:
                return payload.decode(candidate)
            except UnicodeDecodeError:
                continue
        return payload.decode("utf-8", errors="replace")


def github_branch_head(owner: str, repo: str, branch: str) -> str:
    data = http_get_json(f"{API_GITHUB_BASE}/repos/{owner}/{repo}/branches/{urllib.parse.quote(branch)}")
    return data["commit"]["sha"]


def github_tree(owner: str, repo: str, ref: str) -> list[dict]:
    data = http_get_json(
        f"{API_GITHUB_BASE}/repos/{owner}/{repo}/git/trees/{urllib.parse.quote(ref)}?recursive=1"
    )
    return data["tree"]


def raw_github_url(owner: str, repo: str, ref: str, path: str) -> str:
    encoded_parts = [urllib.parse.quote(part) for part in path.split("/")]
    return f"{RAW_GITHUB_BASE}/{owner}/{repo}/{urllib.parse.quote(ref)}/{'/'.join(encoded_parts)}"


def slugify(value: str) -> str:
    lowered = value.strip().lower()
    lowered = re.sub(r"[^a-z0-9]+", "-", lowered)
    return lowered.strip("-") or "untitled"


def markdown_title(text: str) -> str:
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return "Untitled"


def fenced_blocks(text: str, language: str) -> list[str]:
    pattern = re.compile(rf"```{language}\n(.*?)```", re.DOTALL | re.IGNORECASE)
    return [match.group(1).strip() for match in pattern.finditer(text)]


def relative_to_repo(path: Path) -> str:
    return path.resolve().relative_to(REPO_ROOT).as_posix()


def is_text_like(path: str) -> bool:
    return Path(path).suffix.lower() in TEXT_EXTENSIONS


def scan_for_secrets(text: str) -> list[str]:
    findings = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if "<<" in line and ">>" in line:
            continue
        for pattern in SECRET_PATTERNS:
            if pattern.search(line):
                findings.append(pattern.pattern)
    return findings


def print_info(message: str) -> None:
    print(message, file=sys.stderr)


def list_files(root: Path, suffixes: Iterable[str] | None = None) -> list[Path]:
    if not root.exists():
        return []
    paths = [path for path in root.rglob("*") if path.is_file()]
    if suffixes is None:
        return sorted(paths)
    suffix_set = {suffix.lower() for suffix in suffixes}
    return sorted(path for path in paths if path.suffix.lower() in suffix_set)


def safe_read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def try_http_get_text(url: str) -> str | None:
    try:
        return http_get_text(url)
    except urllib.error.HTTPError:
        return None

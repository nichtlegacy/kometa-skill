from __future__ import annotations

import json
import sys
from pathlib import Path

from _common import COMMUNITY_CURATED_ROOT, COMMUNITY_FULL_ROOT, EVALS_ROOT, GOLD_EXAMPLES_ROOT, NORMALIZED_ROOT, RAW_LATEST, SKILLS_ROOT, list_files, relative_to_repo, safe_read_text, scan_for_secrets

REQUIRED_SKILLS = [
    "kometa-router",
    "kometa-config-core",
    "kometa-defaults",
    "kometa-custom-overlays",
    "kometa-custom-collections",
    "kometa-metadata-files",
    "kometa-playlists",
    "kometa-dynamic-collections",
    "kometa-debug-review",
]

MAX_SKILL_LINES = 350
REQUIRED_ROOT_FILES = [
    Path("README.md"),
    Path("LICENSE"),
    Path("skills.sh.json"),
]


def fail(message: str) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(1)


def check_skills() -> None:
    for skill in REQUIRED_SKILLS:
        path = SKILLS_ROOT / skill / "SKILL.md"
        if not path.exists():
            fail(f"Missing skill file: {relative_to_repo(path)}")
        line_count = len(path.read_text(encoding="utf-8").splitlines())
        if line_count > MAX_SKILL_LINES:
            fail(
                f"Skill too long for context budget: {relative_to_repo(path)} has "
                f"{line_count} lines (max {MAX_SKILL_LINES})"
            )
        agent_path = SKILLS_ROOT / skill / "agents" / "openai.yaml"
        if not agent_path.exists():
            fail(f"Missing agent metadata: {relative_to_repo(agent_path)}")


def check_release_metadata() -> None:
    for path in REQUIRED_ROOT_FILES:
        if not path.exists():
            fail(f"Missing release metadata file: {relative_to_repo(path)}")
    skills_metadata = json.loads(Path("skills.sh.json").read_text(encoding="utf-8"))
    grouped = []
    for grouping in skills_metadata.get("groupings", []):
        grouped.extend(grouping.get("skills", []))
    missing = [skill for skill in REQUIRED_SKILLS if skill not in grouped]
    if missing:
        fail(f"skills.sh.json missing skills: {', '.join(missing)}")


def check_mirror() -> None:
    manifest = RAW_LATEST / "manifest.json"
    if not manifest.exists():
        fail("Missing docs mirror manifest")
    payload = json.loads(manifest.read_text(encoding="utf-8"))
    if not payload["upstream"]["commit_sha"]:
        fail("Docs mirror manifest has no commit SHA")


def check_normalized_index() -> None:
    index = NORMALIZED_ROOT / "index.json"
    if not index.exists():
        fail("Missing normalized index")
    payload = json.loads(index.read_text(encoding="utf-8"))
    for page in payload.get("pages", []):
        source = RAW_LATEST / page["source_path"]
        if not source.exists():
            fail(f"Normalized page points to missing raw source: {page['source_path']}")


def check_curated_examples() -> None:
    for path in list_files(COMMUNITY_CURATED_ROOT, suffixes={".yml", ".yaml"}):
        meta_path = path.with_suffix(path.suffix + ".meta.json")
        if not meta_path.exists():
            fail(f"Missing curated example metadata for {relative_to_repo(path)}")
    for path in list_files(GOLD_EXAMPLES_ROOT, suffixes={".yml", ".yaml"}):
        meta_path = path.with_suffix(path.suffix + ".meta.json")
        if not meta_path.exists():
            fail(f"Missing gold example metadata for {relative_to_repo(path)}")
    for path in list_files(COMMUNITY_FULL_ROOT, suffixes={".yml", ".yaml", ".md", ".json", ".txt"}):
        if path.name.endswith(".meta.json") or path.name == "manifest.json":
            continue
        findings = scan_for_secrets(safe_read_text(path))
        if findings:
            fail(f"Potential secret in {relative_to_repo(path)}: {findings[0]}")


def check_evals() -> None:
    evals = EVALS_ROOT / "evals.json"
    if not evals.exists():
        fail("Missing evals.json")
    payload = json.loads(evals.read_text(encoding="utf-8"))
    for entry in payload.get("evals", []):
        prompt_file = EVALS_ROOT / "prompts" / f"{entry['id']}.md"
        if not prompt_file.exists():
            fail(f"Missing prompt file for eval {entry['id']}")
        assertions = entry.get("assertions", [])
        if not assertions:
            fail(f"Eval {entry['id']} has no assertions")
        for assertion in assertions:
            if assertion.get("type") not in {"contains_all", "contains_any", "contains_any_pair", "forbids_all"}:
                fail(f"Eval {entry['id']} uses unknown assertion type {assertion.get('type')}")
            if not assertion.get("name"):
                fail(f"Eval {entry['id']} has unnamed assertion")
        for file_ref in entry.get("files", []):
            target = Path(file_ref)
            if not target.is_absolute():
                target = EVALS_ROOT.parent / file_ref
            if not target.exists():
                fail(f"Missing eval fixture {file_ref}")


def main() -> None:
    check_skills()
    check_release_metadata()
    check_mirror()
    check_normalized_index()
    check_curated_examples()
    check_evals()
    print("Validation passed")


if __name__ == "__main__":
    main()

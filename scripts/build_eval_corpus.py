from __future__ import annotations

from _common import BROKEN_ROOT, COMMUNITY_CURATED_ROOT, EVALS_ROOT, ensure_dir, write_json, write_text

BROKEN_FIXTURES = {
    "broken-config-file-boundary.yml": """libraries:
  Movies:
    collection_files:
      - default: basic
collections:
  Trending:
    trakt_trending: 10
""",
    "broken-overlay-nesting.yml": """overlays:
  Resolution:
  builder_level: show
    plex_search:
      all:
        resolution.not: 4K
""",
    "broken-metadata-top-level.yml": """collections:
  The Matrix:
    match:
      title: The Matrix
    summary: Wrong top level for metadata edits
""",
}

PROMPTS = [
    {
        "id": "generate-minimal-movies-config",
        "skill": "kometa-config-core",
        "prompt": "Create a minimal config.yml for a Movies library using Plex and TMDb.",
        "expected_output": "A valid-looking config.yml with Plex, TMDb, and one Movies library block.",
        "files": [],
    },
    {
        "id": "generate-multi-library-config",
        "skill": "kometa-config-core",
        "prompt": "Create a config.yml with Movies and TV libraries that reference collection, metadata, overlay, and playlist files.",
        "expected_output": "A config.yml that wires multiple file types cleanly under each library.",
        "files": [],
    },
    {
        "id": "generate-default-overlay-block",
        "skill": "kometa-defaults",
        "prompt": "Create a default resolution overlay block with template_variables for top-left placement and transparent background.",
        "expected_output": "An overlay_files entry using a built-in default and template_variables.",
        "files": [],
    },
    {
        "id": "generate-custom-text-overlay",
        "skill": "kometa-custom-overlays",
        "prompt": "Create a custom text overlay file that marks recently added movies with a NEW ribbon.",
        "expected_output": "A custom overlay file with text overlay structure and a sane selector.",
        "files": [],
    },
    {
        "id": "generate-builder-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a collection file for trending sci-fi movies using TMDb or Trakt and include at least one filter.",
        "expected_output": "A collection file with a builder and a filter.",
        "files": [],
    },
    {
        "id": "generate-multi-builder-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a collection file that combines multiple builders and filters for a Top Heist Movies collection.",
        "expected_output": "A collection file with multiple builders and filters.",
        "files": [],
    },
    {
        "id": "generate-metadata-edit",
        "skill": "kometa-metadata-files",
        "prompt": "Create a metadata file that matches The Matrix and updates summary, labels, and audience rating.",
        "expected_output": "A metadata file using the metadata top-level key and match.",
        "files": [],
    },
    {
        "id": "generate-playlist",
        "skill": "kometa-playlists",
        "prompt": "Create a playlist file for Family Movie Night spanning multiple libraries.",
        "expected_output": "A playlist file with valid-looking structure and cross-library guidance.",
        "files": [],
    },
    {
        "id": "generate-dynamic-collection",
        "skill": "kometa-dynamic-collections",
        "prompt": "Create a dynamic collections file that builds genre collections with a shared template.",
        "expected_output": "A dynamic collection example using template-driven generation.",
        "files": [],
    },
    {
        "id": "review-broken-config",
        "skill": "kometa-debug-review",
        "prompt": "Review the broken config fixture and explain what belongs in config.yml vs a separate collection file.",
        "expected_output": "A diagnosis that flags wrong file type placement.",
        "files": ["evals/fixtures/broken-config-file-boundary.yml"],
    },
    {
        "id": "review-broken-overlay",
        "skill": "kometa-debug-review",
        "prompt": "Review the broken overlay fixture and explain the nesting issue.",
        "expected_output": "A diagnosis that flags wrong nesting.",
        "files": ["evals/fixtures/broken-overlay-nesting.yml"],
    },
    {
        "id": "explain-community-example",
        "skill": "kometa-router",
        "prompt": "Explain why a curated community example works and which file type it belongs in.",
        "expected_output": "A routed explanation that identifies the right file type and the important keys.",
        "files": [],
    },
    {
        "id": "reduce-large-example",
        "skill": "kometa-router",
        "prompt": "Reduce a larger community config snippet into the smallest working example for the same task.",
        "expected_output": "A routed answer that trims noise while keeping the required shape.",
        "files": [],
    },
]


def main() -> None:
    ensure_dir(EVALS_ROOT / "prompts")
    ensure_dir(EVALS_ROOT / "fixtures")
    ensure_dir(BROKEN_ROOT)

    for filename, content in BROKEN_FIXTURES.items():
        write_text(EVALS_ROOT / "fixtures" / filename, content)
        write_text(BROKEN_ROOT / filename, content)

    curated_manifest = COMMUNITY_CURATED_ROOT / "manifest.json"
    curated_count = 0
    if curated_manifest.exists():
        import json

        curated_count = json.loads(curated_manifest.read_text(encoding="utf-8"))["community_curated_examples"]

    evals = {"skill_name": "kometa-skill-library", "generated_from_curated_examples": curated_count, "evals": []}
    for item in PROMPTS:
        prompt_path = EVALS_ROOT / "prompts" / f"{item['id']}.md"
        write_text(prompt_path, item["prompt"] + "\n")
        evals["evals"].append(
            {
                "id": item["id"],
                "prompt": item["prompt"],
                "expected_output": item["expected_output"],
                "skill": item["skill"],
                "files": item["files"],
            }
        )

    write_json(EVALS_ROOT / "evals.json", evals)
    print(f"Generated {len(PROMPTS)} eval prompts")


if __name__ == "__main__":
    main()


from __future__ import annotations

from copy import deepcopy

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
        "assertions": [
            {"name": "has libraries root", "type": "contains_all", "strings": ["libraries:", "Movies:"]},
            {"name": "has required connectors", "type": "contains_all", "strings": ["plex:", "tmdb:"]},
            {"name": "does not contain raw collections body", "type": "forbids_all", "strings": ["\ncollections:\n"]},
        ],
    },
    {
        "id": "generate-multi-library-config",
        "skill": "kometa-config-core",
        "prompt": "Create a config.yml with Movies and TV libraries that reference collection, metadata, overlay, and playlist files.",
        "expected_output": "A config.yml that wires multiple file types cleanly under each library.",
        "files": [],
        "assertions": [
            {"name": "has two library mappings", "type": "contains_all", "strings": ["Movies:", "TV"]},
            {"name": "wires file references", "type": "contains_all", "strings": ["collection_files:", "metadata_files:", "overlay_files:", "playlist_files:"]},
            {"name": "playlist files at root", "type": "contains_all", "strings": ["\nplaylist_files:"]},
        ],
    },
    {
        "id": "generate-default-overlay-block",
        "skill": "kometa-defaults",
        "prompt": "Create a default resolution overlay block with template_variables for top-left placement and transparent background.",
        "expected_output": "An overlay_files entry using a built-in default and template_variables.",
        "files": [],
        "assertions": [
            {"name": "uses default reference", "type": "contains_all", "strings": ["default: resolution", "template_variables:"]},
            {"name": "contains placement variables", "type": "contains_any", "strings": ["horizontal_align:", "vertical_align:"]},
            {"name": "does not invent overlay body", "type": "forbids_all", "strings": ["\noverlays:\n"]},
        ],
    },
    {
        "id": "generate-custom-text-overlay",
        "skill": "kometa-custom-overlays",
        "prompt": "Create a custom text overlay file that marks recently added movies with a NEW ribbon.",
        "expected_output": "A custom overlay file with text overlay structure and a sane selector.",
        "files": [],
        "assertions": [
            {"name": "has overlay file root", "type": "contains_all", "strings": ["overlays:"]},
            {"name": "uses text overlay", "type": "contains_all", "strings": ["name: text(", "overlay:"]},
            {"name": "has selector", "type": "contains_any", "strings": ["plex_search:", "plex_all:"]},
        ],
    },
    {
        "id": "generate-builder-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a collection file for trending sci-fi movies using TMDb or Trakt and include at least one filter.",
        "expected_output": "A collection file with a builder and a filter.",
        "files": [],
        "assertions": [
            {"name": "has collections root", "type": "contains_all", "strings": ["collections:"]},
            {"name": "uses tmdb or trakt builder", "type": "contains_any", "strings": ["tmdb_", "trakt_"]},
            {"name": "contains filter or smart label", "type": "contains_any", "strings": ["filters:", "smart_label:", "genre:", "year:"]},
        ],
    },
    {
        "id": "generate-multi-builder-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a collection file that combines multiple builders and filters for a Top Heist Movies collection.",
        "expected_output": "A collection file with multiple builders and filters.",
        "files": [],
        "assertions": [
            {"name": "has multiple builder families", "type": "contains_any_pair", "strings": ["tmdb_", "trakt_", "imdb_", "plex_search"]},
            {"name": "has collection settings", "type": "contains_any", "strings": ["sync_mode:", "collection_order:", "summary:"]},
            {"name": "stays in collection file shape", "type": "forbids_all", "strings": ["\nlibraries:\n", "\nplaylists:\n"]},
        ],
    },
    {
        "id": "generate-metadata-edit",
        "skill": "kometa-metadata-files",
        "prompt": "Create a metadata file that matches The Matrix and updates summary, labels, and audience rating.",
        "expected_output": "A metadata file using the metadata top-level key and match.",
        "files": [],
        "assertions": [
            {"name": "has metadata root", "type": "contains_all", "strings": ["metadata:", "match:"]},
            {"name": "updates expected fields", "type": "contains_any", "strings": ["summary:", "label:", "audience_rating:"]},
            {"name": "does not use collections root", "type": "forbids_all", "strings": ["\ncollections:\n"]},
        ],
    },
    {
        "id": "generate-playlist",
        "skill": "kometa-playlists",
        "prompt": "Create a playlist file for Family Movie Night spanning multiple libraries.",
        "expected_output": "A playlist file with valid-looking structure and cross-library guidance.",
        "files": [],
        "assertions": [
            {"name": "has playlists root", "type": "contains_all", "strings": ["playlists:", "libraries:"]},
            {"name": "supports cross-library shape", "type": "contains_any", "strings": ["Movies, TV Shows", "-", "sync_to_users:"]},
            {"name": "uses single builder", "type": "contains_any", "strings": ["trakt_list:", "tvdb_list:", "tmdb_list:"]},
        ],
    },
    {
        "id": "generate-dynamic-collection",
        "skill": "kometa-dynamic-collections",
        "prompt": "Create a dynamic collections file that builds genre collections with a shared template.",
        "expected_output": "A dynamic collection example using template-driven generation.",
        "files": [],
        "assertions": [
            {"name": "has dynamic collections root", "type": "contains_all", "strings": ["dynamic_collections:", "type: genre"]},
            {"name": "has template behavior", "type": "contains_any", "strings": ["template:", "title_format:", "exclude:"]},
            {"name": "stays out of config root", "type": "forbids_all", "strings": ["\nlibraries:\n"]},
        ],
    },
    {
        "id": "review-broken-config",
        "skill": "kometa-debug-review",
        "prompt": "Review the broken config fixture and explain what belongs in config.yml vs a separate collection file.",
        "expected_output": "A diagnosis that flags wrong file type placement.",
        "files": ["evals/fixtures/broken-config-file-boundary.yml"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["Target file type", "wrong file type", "fixed YAML"]},
            {"name": "calls out collections in config", "type": "contains_any", "strings": ["collection file", "collections: body belongs"]},
            {"name": "classifies config.yml target", "type": "contains_any", "strings": ["config.yml"]},
        ],
    },
    {
        "id": "review-broken-overlay",
        "skill": "kometa-debug-review",
        "prompt": "Review the broken overlay fixture and explain the nesting issue.",
        "expected_output": "A diagnosis that flags wrong nesting.",
        "files": ["evals/fixtures/broken-overlay-nesting.yml"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["wrong nesting", "fixed YAML"]},
            {"name": "identifies overlay file", "type": "contains_any", "strings": ["overlay file", "overlays:"]},
            {"name": "mentions malformed nesting", "type": "contains_any", "strings": ["builder_level", "aligned incorrectly", "nesting"]},
        ],
    },
    {
        "id": "explain-community-example",
        "skill": "kometa-router",
        "prompt": "Explain why a curated community example works and which file type it belongs in.",
        "expected_output": "A routed explanation that identifies the right file type and the important keys.",
        "files": ["examples/gold/gold-custom-year-overlay.yml"],
        "assertions": [
            {"name": "states target file type", "type": "contains_all", "strings": ["Target file type:", "Chosen skill:"]},
            {"name": "routes to overlay work", "type": "contains_any", "strings": ["overlay file", "kometa-custom-overlays"]},
            {"name": "explains key fields", "type": "contains_any", "strings": ["overlays:", "plex_all:", "text("]},
        ],
    },
    {
        "id": "reduce-large-example",
        "skill": "kometa-router",
        "prompt": "Reduce a larger community config snippet into the smallest working example for the same task.",
        "expected_output": "A routed answer that trims noise while keeping the required shape.",
        "files": ["examples/community/curated/bullmoose20-defaults-heavy-config.yml", "examples/gold/gold-library-wiring.yml"],
        "assertions": [
            {"name": "states routed target", "type": "contains_all", "strings": ["Target file type:", "Chosen skill:"]},
            {"name": "produces a smaller equivalent", "type": "contains_any", "strings": ["libraries:", "collection_files:", "overlay_files:"]},
            {"name": "avoids copying the whole source", "type": "forbids_all", "strings": ["National Film Registry Awards", "Toronto International Film Festival Awards"]},
        ],
    },
]

KNOWN_ASSERTION_TYPES = {
    "contains_all",
    "contains_any",
    "contains_any_pair",
    "forbids_all",
}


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
                "assertions": deepcopy(item["assertions"]),
            }
        )

    write_json(EVALS_ROOT / "evals.json", evals)
    print(f"Generated {len(PROMPTS)} eval prompts")


if __name__ == "__main__":
    main()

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
    "broken-collection-shape.yml": """collections:
  Top Heist Movies:
    builders:
      - tmdb_discover:
          with_keywords: 10051
      - imdb_search:
          interests: heist
    collection_order: custom.asc
    sync_mode: sync
""",
    "broken-playlist-multi-builder.yml": """playlists:
  Mixed Sources:
    libraries: Movies, TV Shows
    trakt_list: https://trakt.tv/users/example/lists/mixed
    imdb_list: https://www.imdb.com/list/ls000000001/
""",
    "broken-report-path-placement.yml": """settings:
  report_path: config/reports/movies.yml
libraries:
  Movies:
    collection_files:
      - file: config/collections/movies.yml
""",
    "broken-operations-under-settings.yml": """settings:
  operations:
    split_duplicates: true
libraries:
  Movies:
    collection_files:
      - file: config/collections/movies.yml
""",
    "broken-operation-schedule-map.yml": """libraries:
  Movies:
    operations:
      schedule: weekly(friday)
      split_duplicates: true
      mass_critic_rating_update:
        - tmdb
        - imdb
""",
    "broken-report-path-file-block.yml": """libraries:
  Movies:
    collection_files:
      - file: config/collections/movies.yml
        report_path: config/reports/movies.yml
settings:
  save_report: true
""",
    "broken-asset-workflow-no-item-scan.yml": """libraries:
  Movies:
    overlay_files:
      - default: resolution
settings:
  asset_directory: config/assets
  prioritize_assets: true
  asset_folders: true
""",
    "broken-template-variable-conflict.yml": """templates:
  Ranked:
    default:
      my_sync_mode: sync
    optional:
      - my_sync_mode
    sync_mode: <<my_sync_mode>>
collections:
  Trending:
    template:
      name: Ranked
""",
    "broken-template-file-boundary.yml": """libraries:
  Movies:
    collection_files:
      - file: config/collections/movies.yml
external_templates:
  - file: config/templates/shared.yml
collections:
  Trending:
    template:
      name: Ranked
      slug: trending
""",
    "broken-smart-label-shape.yml": """collections:
  Marvel Cinematic Universe:
    smart_label:
      sort_by: release.desc
    all:
      label: <<smart_label>>
""",
    "broken-default-ratings-no-variables.yml": """overlay_files:
  - default: ratings
""",
    "broken-default-streaming-unsupported-region-toggle.yml": """overlay_files:
  - default: streaming
    template_variables:
      region: uk
      use_disney: false
""",
    "broken-default-resolution-4k-library.yml": """libraries:
  4K Movies:
    overlay_files:
      - default: resolution
""",
    "broken-default-languages-human-names.yml": """overlay_files:
  - default: languages
    template_variables:
      languages:
        - English
        - Japanese
""",
    "broken-default-network-custom-toggle.yml": """overlay_files:
  - default: network
    template_variables:
      use_hbo: false
      style: white
""",
    "broken-default-studio-custom-toggle.yml": """overlay_files:
  - default: studio
    template_variables:
      use_pixar: false
      style: bigger
""",
    "broken-tmdb-watch-region.yml": """collections:
  Streaming Action In Germany:
    tmdb_discover:
      with_genres: 28
      with_watch_providers: 8|9
      watch_region: de
      sort_by: popularity.desc
    collection_order: custom
    sync_mode: sync
""",
    "broken-imdb-language-code.yml": """collections:
  German Crime Thrillers:
    imdb_search:
      type: movie
      keyword: thriller
      language.primary: de
      rating.gte: 6.5
      votes.gte: 10000
""",
    "broken-trakt-share-link.yml": """collections:
  Reddit Top 250:
    trakt_list: https://trakt.tv/shares/lists/123456
    collection_order: custom
    sync_mode: sync
""",
    "broken-mdblist-comma-string.yml": """collections:
  Combined Lists:
    mdblist_list: https://mdblist.com/lists/example/one, https://mdblist.com/lists/example/two
    collection_order: custom
    sync_mode: sync
""",
    "broken-letterboxd-tv-assumption.yml": """collections:
  TV Favorites:
    letterboxd_list_details:
      url: https://letterboxd.com/example/list/tv-favorites/
      limit: 20
    collection_order: custom
    sync_mode: sync
""",
    "broken-mal-empty-search.yml": """collections:
  MAL Search:
    mal_search:
    collection_order: custom
    sync_mode: sync
""",
    "risky-overlay-bloat-config.yml": """libraries:
  Movies:
    overlay_files:
      - default: resolution
    reapply_overlays: true
    operations:
      mass_poster_update:
        source: tmdb
settings:
  asset_directory: config/assets
  prioritize_assets: false
""",
    "log-trakt-missing-config.log": """| Loading Collection File: config/collections/trending.yml                                            |
|                                                                                                    |
| Top Heist Movies                                                                                   |
[ERROR] Collection Error: trakt_list requires Trakt to be configured                                 |
""",
    "log-overlay-already-overlaid.log": """| Loading Overlay File: config/overlays/movies.yml                                                   |
|                                                                                                    |
| The Expanse - Season 01                                                                            |
[ERROR] Overlay Error: This item's poster already has an Overlay. There is no Kometa setting to change; manual attention required.
""",
    "log-playlist-library-not-defined.log": """| Loading Playlist File: config/playlists/shared.yml                                                 |
|                                                                                                    |
| Friday Night Mix                                                                                   |
[ERROR] Playlist Error: Library: Anime not defined                                                   |
""",
    "log-overlay-corrupt-original-poster.log": """| Loading Overlay File: config/overlays/tv.yml                                                       |
|                                                                                                    |
| The Expanse - Season 01                                                                            |
[ERROR] Overlay Error: cannot identify image file '/config/overlays/TV Shows Original Posters/18482.jpg'
""",
    "log-plex-no-items-found.log": """| Loading Collection File: config/collections/resolution.yml                                         |
|                                                                                                    |
| Missing 4K Upgrades                                                                                |
[ERROR] Plex Error: No Items found in Plex                                                           |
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
        "id": "generate-default-collection-block",
        "skill": "kometa-defaults",
        "prompt": "Create a default imdb collection block that disables popular and lowest, pins the top chart, and schedules the file weekly on Wednesday.",
        "expected_output": "A collection_files default call with key-specific and file-wide template_variables.",
        "files": [],
        "assertions": [
            {"name": "uses collection default call", "type": "contains_all", "strings": ["collection_files:", "default: imdb", "template_variables:"]},
            {"name": "uses per-key toggles", "type": "contains_all", "strings": ["use_popular: false", "use_lowest: false"]},
            {"name": "uses file-wide scheduling or ordering", "type": "contains_any", "strings": ["schedule: weekly(wednesday)", "collection_order:"]},
        ],
    },
    {
        "id": "generate-default-playlist-block",
        "skill": "kometa-defaults",
        "prompt": "Create a default playlist block that keeps the MCU playlist, disables X-Men, uses Movies and TV Shows libraries, and enables radarr_add_missing.",
        "expected_output": "A root playlist_files default call for the built-in playlist default.",
        "files": [],
        "assertions": [
            {"name": "uses root playlist default", "type": "contains_all", "strings": ["playlist_files:", "default: playlist", "template_variables:"]},
            {"name": "uses playlist toggles", "type": "contains_any", "strings": ["use_mcu: true", "use_xmen: false"]},
            {"name": "uses libraries or radarr variable", "type": "contains_any", "strings": ["libraries:", "radarr_add_missing: true"]},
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
        "id": "generate-default-ribbon-priority-block",
        "skill": "kometa-defaults",
        "prompt": "Create a default ribbon overlay block that disables the common ribbon and forces IMDb to win when ribbons overlap.",
        "expected_output": "An overlay_files default call using per-key weight and toggle variables.",
        "files": [],
        "assertions": [
            {"name": "uses ribbon default call", "type": "contains_all", "strings": ["default: ribbon", "template_variables:"]},
            {"name": "uses priority and toggle variables", "type": "contains_all", "strings": ["weight_IMDB:", "use_common: false"]},
            {"name": "stays out of custom overlay shape", "type": "forbids_all", "strings": ["\noverlays:\n"]},
        ],
    },
    {
        "id": "generate-default-seasonal-block",
        "skill": "kometa-defaults",
        "prompt": "Create a seasonal default collection block that disables the Independence Day entry, turns separators off, and schedules the Valentine entry only for February 10 through February 15.",
        "expected_output": "A collection_files default call with deeper per-key template variables.",
        "files": [],
        "assertions": [
            {"name": "uses seasonal default call", "type": "contains_all", "strings": ["collection_files:", "default: seasonal", "template_variables:"]},
            {"name": "uses per-key seasonal toggles", "type": "contains_all", "strings": ["use_independence: false", "use_separator: false"]},
            {"name": "uses per-key schedule override", "type": "contains_any", "strings": ["schedule_valentine: range(02/10-02/15)", "schedule_valentine:"]},
        ],
    },
    {
        "id": "generate-default-ratings-block",
        "skill": "kometa-defaults",
        "prompt": "Create a default ratings overlay block for episodes that uses critic and audience ratings on the right side and make the builder_level explicit.",
        "expected_output": "An overlay_files default call for ratings with explicit rating slots and episode scope.",
        "files": [],
        "assertions": [
            {"name": "uses ratings default", "type": "contains_all", "strings": ["default: ratings", "template_variables:"]},
            {"name": "uses rating slot variables", "type": "contains_any", "strings": ["rating1:", "rating2:", "rating1_image:", "rating2_image:"]},
            {"name": "uses episode builder level", "type": "contains_all", "strings": ["builder_level: episode"]},
        ],
    },
    {
        "id": "generate-default-streaming-block",
        "skill": "kometa-defaults",
        "prompt": "Create a default streaming overlay block that only shows originals, disables Disney+, and makes Amazon win overlap conflicts.",
        "expected_output": "An overlay_files default call for streaming using originals_only, per-service toggles, and weights.",
        "files": [],
        "assertions": [
            {"name": "uses streaming default", "type": "contains_all", "strings": ["default: streaming", "template_variables:"]},
            {"name": "uses originals and toggle", "type": "contains_all", "strings": ["originals_only: true", "use_disney: false"]},
            {"name": "uses service weight", "type": "contains_any", "strings": ["weight_amazon:", "weight_netflix:", "weight_disney:"]},
        ],
    },
    {
        "id": "generate-default-resolution-4k-block",
        "skill": "kometa-defaults",
        "prompt": "Create a default resolution overlay block for a 4K-only library and disable all lower-resolution keys for performance.",
        "expected_output": "An overlay_files default call that trims lower-resolution overlays.",
        "files": [],
        "assertions": [
            {"name": "uses resolution default", "type": "contains_all", "strings": ["default: resolution", "template_variables:"]},
            {"name": "disables lower resolutions", "type": "contains_all", "strings": ["use_1080p: false", "use_720p: false", "use_576p: false", "use_480p: false"]},
            {"name": "stays in default block shape", "type": "forbids_all", "strings": ["\noverlays:\n"]},
        ],
    },
    {
        "id": "generate-default-languages-block",
        "skill": "kometa-defaults",
        "prompt": "Create a default languages overlay block that shows English and Japanese subtitle flags in square style.",
        "expected_output": "An overlay_files default call for languages with explicit codes and subtitle mode.",
        "files": [],
        "assertions": [
            {"name": "uses languages default", "type": "contains_all", "strings": ["default: languages", "template_variables:"]},
            {"name": "uses codes and subtitle mode", "type": "contains_all", "strings": ["use_subtitles: true", "- en", "- ja"]},
            {"name": "uses style", "type": "contains_any", "strings": ["style: square", "style: half", "style: round"]},
        ],
    },
    {
        "id": "generate-default-network-block",
        "skill": "kometa-defaults",
        "prompt": "Create a default network overlay block for TV episodes using the white style and a lower vertical offset.",
        "expected_output": "An overlay_files default call for network overlays scoped to episodes.",
        "files": [],
        "assertions": [
            {"name": "uses network default", "type": "contains_all", "strings": ["default: network", "template_variables:"]},
            {"name": "uses white style and offset", "type": "contains_all", "strings": ["style: white", "vertical_offset:"]},
            {"name": "uses episode builder level", "type": "contains_all", "strings": ["builder_level: episode"]},
        ],
    },
    {
        "id": "generate-default-studio-block",
        "skill": "kometa-defaults",
        "prompt": "Create a default studio overlay block for seasons using the bigger style at the bottom-left corner.",
        "expected_output": "An overlay_files default call for studio overlays with season scope and placement overrides.",
        "files": [],
        "assertions": [
            {"name": "uses studio default", "type": "contains_all", "strings": ["default: studio", "template_variables:"]},
            {"name": "uses style and placement", "type": "contains_all", "strings": ["style: bigger", "vertical_align: bottom", "horizontal_align: left"]},
            {"name": "uses season builder level", "type": "contains_all", "strings": ["builder_level: season"]},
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
        "id": "generate-textfile-ranked-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a collection file for a hand-curated watchlist driven by config/lists/watchlist.txt and keep the file order exactly.",
        "expected_output": "A collection file using the text_file builder with custom ordering preserved.",
        "files": [],
        "assertions": [
            {"name": "uses text file builder", "type": "contains_all", "strings": ["collections:", "text_file: config/lists/watchlist.txt"]},
            {"name": "preserves text file order", "type": "contains_all", "strings": ["collection_order: custom", "sync_mode: sync"]},
            {"name": "stays in collection file shape", "type": "forbids_all", "strings": ["\nlibraries:\n", "\noverlays:\n"]},
        ],
    },
    {
        "id": "generate-textfile-episode-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a show collection file that builds an episode-level Tracker Episodes collection from config/lists/tracker-episodes.txt and keeps that list order.",
        "expected_output": "A collection file using text_file with builder_level episode.",
        "files": [],
        "assertions": [
            {"name": "uses episode builder level", "type": "contains_all", "strings": ["collections:", "builder_level: episode", "text_file: config/lists/tracker-episodes.txt"]},
            {"name": "preserves order", "type": "contains_all", "strings": ["collection_order: custom", "sync_mode: sync"]},
            {"name": "stays out of config shape", "type": "forbids_all", "strings": ["\nlibraries:\n"]},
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
        "id": "generate-tmdb-discover-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a collection file for high rated sci-fi movies using TMDb discover, sorted by vote average and limited to well-voted titles.",
        "expected_output": "A collection file that uses tmdb_discover with rating and vote constraints.",
        "files": [],
        "assertions": [
            {"name": "uses tmdb discover", "type": "contains_all", "strings": ["collections:", "tmdb_discover:"]},
            {"name": "uses tmdb discover ranking fields", "type": "contains_all", "strings": ["sort_by: vote_average.desc", "vote_count."]},
            {"name": "uses ranked collection settings", "type": "contains_any", "strings": ["collection_order: custom", "sync_mode: sync"]},
        ],
    },
    {
        "id": "generate-tmdb-watch-provider-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a TMDb discover collection for popular action movies on providers 8 or 9 in Germany using flatrate monetization.",
        "expected_output": "A collection file using TMDb provider and region filters correctly.",
        "files": [],
        "assertions": [
            {"name": "uses tmdb discover", "type": "contains_all", "strings": ["collections:", "tmdb_discover:"]},
            {"name": "uses provider and region filters", "type": "contains_all", "strings": ["with_watch_providers:", "watch_region: DE", "with_watch_monetization_types: flatrate"]},
            {"name": "uses ranked settings", "type": "contains_any", "strings": ["collection_order: custom", "sync_mode: sync"]},
        ],
    },
    {
        "id": "generate-imdb-search-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a collection file for top heist movies using IMDb search with rating and votes thresholds.",
        "expected_output": "A collection file that uses imdb_search for a ranked niche collection.",
        "files": [],
        "assertions": [
            {"name": "uses imdb search", "type": "contains_all", "strings": ["collections:", "imdb_search:"]},
            {"name": "uses imdb search criteria", "type": "contains_any", "strings": ["interests: heist", "keyword: heist", "genre: crime"]},
            {"name": "uses ranking thresholds", "type": "contains_any", "strings": ["rating.gte:", "votes.gte:", "sort_by:"]},
        ],
    },
    {
        "id": "generate-imdb-language-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create an IMDb search collection for German-language crime thrillers with strong ratings and vote counts.",
        "expected_output": "A collection file using IMDb language and keyword filters correctly.",
        "files": [],
        "assertions": [
            {"name": "uses imdb search", "type": "contains_all", "strings": ["collections:", "imdb_search:"]},
            {"name": "uses imdb language and topic fields", "type": "contains_any", "strings": ["language.primary: ger", "language: ger", "keyword: thriller"]},
            {"name": "uses ranking thresholds", "type": "contains_any", "strings": ["rating.gte:", "votes.gte:", "sort_by:"]},
        ],
    },
    {
        "id": "generate-plex-local-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a local Plex collection for unwatched 2024 movies sorted by release date.",
        "expected_output": "A Plex-local collection using smart_filter or plex_search.",
        "files": [],
        "assertions": [
            {"name": "uses plex local builder", "type": "contains_any", "strings": ["smart_filter:", "plex_search:"]},
            {"name": "uses local watch state and year", "type": "contains_any", "strings": ["unplayed: true", "year: 2024", "year.gte: 2024"]},
            {"name": "sorts by release", "type": "contains_any", "strings": ["sort_by: release.desc", "release.desc"]},
        ],
    },
    {
        "id": "generate-tautulli-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a collection file for the most popular movies in the last 30 days using Tautulli.",
        "expected_output": "A collection file that uses tautulli_popular with ranked settings.",
        "files": [],
        "assertions": [
            {"name": "uses tautulli builder", "type": "contains_all", "strings": ["collections:", "tautulli_popular:"]},
            {"name": "uses tautulli time window", "type": "contains_any", "strings": ["list_days: 30", "list_size:"]},
            {"name": "uses ranked collection settings", "type": "contains_all", "strings": ["sync_mode: sync", "collection_order: custom"]},
        ],
    },
    {
        "id": "generate-tvdb-list-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a collection file from a TVDb list and pull list details into the collection metadata.",
        "expected_output": "A collection file that uses a TVDb list details builder with ranked settings.",
        "files": [],
        "assertions": [
            {"name": "uses tvdb builder", "type": "contains_any", "strings": ["tvdb_list:", "tvdb_list_details:"]},
            {"name": "uses collection root", "type": "contains_all", "strings": ["collections:"]},
            {"name": "uses ranked settings", "type": "contains_all", "strings": ["collection_order: custom", "sync_mode: sync"]},
        ],
    },
    {
        "id": "generate-mdblist-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a collection file from an MDBList top movies list sorted by IMDb rating with a limit of 10.",
        "expected_output": "A collection file that uses mdblist_list with sort_by and limit.",
        "files": [],
        "assertions": [
            {"name": "uses mdblist builder", "type": "contains_all", "strings": ["mdblist_list:"]},
            {"name": "uses mdblist object shape", "type": "contains_any", "strings": ["url:", "sort_by:", "limit: 10"]},
            {"name": "preserves ranked order", "type": "contains_all", "strings": ["collection_order: custom", "sync_mode: sync"]},
        ],
    },
    {
        "id": "generate-trakt-list-details-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a collection file from a Trakt list URL and import the list description into the collection metadata.",
        "expected_output": "A collection file using trakt_list_details with ranked settings.",
        "files": [],
        "assertions": [
            {"name": "uses trakt list details", "type": "contains_all", "strings": ["collections:", "trakt_list_details:"]},
            {"name": "uses normal list URL", "type": "contains_any", "strings": ["https://trakt.tv/users/", "/lists/"]},
            {"name": "uses ranked settings", "type": "contains_all", "strings": ["collection_order: custom", "sync_mode: sync"]},
        ],
    },
    {
        "id": "generate-trakt-chart-window-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a Trakt chart collection for monthly watched science-fiction titles with a limit of 25.",
        "expected_output": "A collection file using trakt_chart with a valid time period and genre filter.",
        "files": [],
        "assertions": [
            {"name": "uses trakt chart", "type": "contains_all", "strings": ["collections:", "trakt_chart:"]},
            {"name": "uses time window and genre", "type": "contains_all", "strings": ["chart: watched", "time_period: monthly", "genres: science-fiction"]},
            {"name": "uses limit or ranked settings", "type": "contains_any", "strings": ["limit: 25", "collection_order: custom", "sync_mode: sync"]},
        ],
    },
    {
        "id": "generate-mdblist-object-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create an MDBList collection using object form with a URL, limit 20, and rank ascending sort.",
        "expected_output": "A collection file that uses mdblist_list object form cleanly.",
        "files": [],
        "assertions": [
            {"name": "uses mdblist object form", "type": "contains_all", "strings": ["collections:", "mdblist_list:", "url:", "limit: 20", "sort_by: rank.asc"]},
            {"name": "uses ranked settings", "type": "contains_any", "strings": ["collection_order: custom", "sync_mode: sync"]},
            {"name": "stays out of config shape", "type": "forbids_all", "strings": ["\nlibraries:\n"]},
        ],
    },
    {
        "id": "generate-letterboxd-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a collection file from a Letterboxd list, but only keep 1990s entries and import list details.",
        "expected_output": "A collection file that uses a Letterboxd details builder with a year filter.",
        "files": [],
        "assertions": [
            {"name": "uses letterboxd details builder", "type": "contains_any", "strings": ["letterboxd_list_details:", "letterboxd_list:"]},
            {"name": "uses letterboxd filter", "type": "contains_any", "strings": ["year: 1990-1999", "limit:"]},
            {"name": "uses ranked settings", "type": "contains_all", "strings": ["collection_order: custom", "sync_mode: sync"]},
        ],
    },
    {
        "id": "generate-letterboxd-note-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a Letterboxd collection from a list URL that only keeps four- and five-star entries marked with a rewatch note.",
        "expected_output": "A collection file using Letterboxd list filters on rating and note.",
        "files": [],
        "assertions": [
            {"name": "uses letterboxd builder", "type": "contains_any", "strings": ["letterboxd_list_details:", "letterboxd_list:"]},
            {"name": "uses note or rating filters", "type": "contains_all", "strings": ["rating:", "note:"]},
            {"name": "uses ranked settings", "type": "contains_any", "strings": ["collection_order: custom", "sync_mode: sync"]},
        ],
    },
    {
        "id": "generate-anilist-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a collection file for the current anime season using AniList search sorted by popularity.",
        "expected_output": "A collection file that uses anilist_search with season-aware fields.",
        "files": [],
        "assertions": [
            {"name": "uses anilist search", "type": "contains_all", "strings": ["anilist_search:"]},
            {"name": "uses season or anime fields", "type": "contains_any", "strings": ["season:", "year:", "sort_by: popular"]},
            {"name": "uses ranked settings", "type": "contains_all", "strings": ["collection_order: custom", "sync_mode: sync"]},
        ],
    },
    {
        "id": "generate-anilist-country-tag-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create an AniList search collection for Japanese pirate anime sorted by popularity.",
        "expected_output": "A collection file using AniList tag and country filters.",
        "files": [],
        "assertions": [
            {"name": "uses anilist search", "type": "contains_all", "strings": ["collections:", "anilist_search:"]},
            {"name": "uses tag and country", "type": "contains_all", "strings": ["tag: Pirates", "country: JP"]},
            {"name": "uses ranked settings", "type": "contains_all", "strings": ["collection_order: custom", "sync_mode: sync"]},
        ],
    },
    {
        "id": "generate-anidb-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a collection file for pirate-themed anime using AniDB tags.",
        "expected_output": "A collection file that uses an AniDB tag builder in a ranked collection shape.",
        "files": [],
        "assertions": [
            {"name": "uses anidb builder", "type": "contains_any", "strings": ["anidb_tag_name:", "anidb_tag:", "anidb_relation:"]},
            {"name": "uses collection root", "type": "contains_all", "strings": ["collections:"]},
            {"name": "uses ranked settings", "type": "contains_any", "strings": ["collection_order: custom", "sync_mode: sync"]},
        ],
    },
    {
        "id": "generate-anidb-relation-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a collection file that expands the full Sword Art Online franchise from one AniDB relation anchor.",
        "expected_output": "A collection file using anidb_relation with a valid AniDB anchor.",
        "files": [],
        "assertions": [
            {"name": "uses anidb relation", "type": "contains_all", "strings": ["collections:", "anidb_relation:"]},
            {"name": "uses a relation anchor value", "type": "contains_any", "strings": ["8692", "https://anidb.net/anime/"]},
            {"name": "stays in collection shape", "type": "forbids_all", "strings": ["\nlibraries:\n"]},
        ],
    },
    {
        "id": "generate-mal-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a collection file for top action anime using MyAnimeList search and sort by score descending.",
        "expected_output": "A collection file that uses mal_search with genre and score ordering.",
        "files": [],
        "assertions": [
            {"name": "uses mal search", "type": "contains_all", "strings": ["mal_search:"]},
            {"name": "uses mal search criteria", "type": "contains_any", "strings": ["genre: Action", "sort_by: score.desc", "limit:"]},
            {"name": "uses ranked settings", "type": "contains_all", "strings": ["collection_order: custom", "sync_mode: sync"]},
        ],
    },
    {
        "id": "generate-mal-studio-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a MyAnimeList search collection for top Bones TV anime with a score floor of 7.5.",
        "expected_output": "A collection file using MAL studio and score filters.",
        "files": [],
        "assertions": [
            {"name": "uses mal search", "type": "contains_all", "strings": ["collections:", "mal_search:"]},
            {"name": "uses studio and score", "type": "contains_all", "strings": ["studio: Bones", "score.gte: 7.5"]},
            {"name": "uses ranked settings", "type": "contains_all", "strings": ["collection_order: custom", "sync_mode: sync"]},
        ],
    },
    {
        "id": "generate-template-based-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a collection file that imports an external template and uses it for an actor collection.",
        "expected_output": "A collection file that uses external_templates and a template call correctly.",
        "files": [],
        "assertions": [
            {"name": "uses external templates", "type": "contains_all", "strings": ["external_templates:", "file:"]},
            {"name": "uses template call", "type": "contains_all", "strings": ["template:", "name:"]},
            {"name": "stays in collection file shape", "type": "contains_all", "strings": ["collections:"]},
        ],
    },
    {
        "id": "generate-template-reuse-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a collection file that imports external templates from config/templates/shared.yml and uses a shared PersonList template for directors.",
        "expected_output": "A collection file that uses external_templates and a shared template call cleanly.",
        "files": [],
        "assertions": [
            {"name": "imports external templates", "type": "contains_all", "strings": ["external_templates:", "file: config/templates/shared.yml"]},
            {"name": "uses template reuse call", "type": "contains_all", "strings": ["template:", "name: PersonList"]},
            {"name": "passes role-like variable", "type": "contains_any", "strings": ["role: director", "person:", "slug:"]},
        ],
    },
    {
        "id": "generate-smart-label-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a collection file that pulls an MCU Trakt list and turns it into a Plex smart collection sorted by release date.",
        "expected_output": "A collection file using a real builder plus smart_label.",
        "files": [],
        "assertions": [
            {"name": "uses a real upstream builder", "type": "contains_any", "strings": ["trakt_list:", "tmdb_list:", "imdb_list:"]},
            {"name": "uses smart label shape", "type": "contains_any", "strings": ["smart_label: release.desc", "smart_label:", "sort_by: release.desc"]},
            {"name": "stays in collection file shape", "type": "contains_all", "strings": ["collections:"]},
        ],
    },
    {
        "id": "generate-boxofficemojo-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a collection file for this year's worldwide box office using BoxOfficeMojo.",
        "expected_output": "A collection file that uses a BoxOfficeMojo ranked builder.",
        "files": [],
        "assertions": [
            {"name": "uses mojo builder", "type": "contains_any", "strings": ["mojo_world:", "mojo_domestic:", "mojo_all_time:"]},
            {"name": "uses chart argument", "type": "contains_any", "strings": ["year: current", "chart:"]},
            {"name": "uses ranked settings", "type": "contains_any", "strings": ["collection_order: custom", "sync_mode: sync"]},
        ],
    },
    {
        "id": "generate-sonarr-tag-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a collection file for Sonarr series tagged anime, and mention the Sonarr dependency.",
        "expected_output": "A collection file that uses sonarr_taglist in a valid collection shape.",
        "files": [],
        "assertions": [
            {"name": "uses sonarr tag builder", "type": "contains_all", "strings": ["collections:", "sonarr_taglist:"]},
            {"name": "stays in collection shape", "type": "forbids_all", "strings": ["\nlibraries:\n", "\nplaylists:\n"]},
            {"name": "names dependency in caveats likely", "type": "contains_any", "strings": ["Sonarr", "dependency", "config"]},
        ],
    },
    {
        "id": "generate-library-operations-block",
        "skill": "kometa-config-core",
        "prompt": "Create a config.yml snippet for a Movies library that enables assets_for_all, assets_for_all_collections, metadata_backup, split_duplicates, and an audience rating sync from IMDb.",
        "expected_output": "A library config snippet with operations under the right level.",
        "files": [],
        "assertions": [
            {"name": "uses operations at library level", "type": "contains_all", "strings": ["libraries:", "Movies:", "operations:"]},
            {"name": "uses asset and cleanup operations", "type": "contains_all", "strings": ["assets_for_all: true", "assets_for_all_collections: true", "split_duplicates: true"]},
            {"name": "uses metadata backup or rating sync", "type": "contains_any", "strings": ["metadata_backup:", "mass_audience_rating_update:", "imdb"]},
        ],
    },
    {
        "id": "generate-scheduled-operation-blocks",
        "skill": "kometa-config-core",
        "prompt": "Create a config.yml snippet with scheduled operation blocks for Movies: Friday should update critic ratings from TMDb, Saturday should split duplicates.",
        "expected_output": "A library config snippet that uses operations as a YAML list with per-block schedules.",
        "files": [],
        "assertions": [
            {"name": "uses operations list shape", "type": "contains_all", "strings": ["libraries:", "Movies:", "operations:", "- schedule: weekly(friday)"]},
            {"name": "uses friday rating block", "type": "contains_any", "strings": ["mass_critic_rating_update: tmdb", "mass_critic_rating_update:", "tmdb"]},
            {"name": "uses saturday cleanup block", "type": "contains_all", "strings": ["weekly(saturday)", "split_duplicates: true"]},
        ],
    },
    {
        "id": "generate-delete-unconfigured-collections-operation",
        "skill": "kometa-config-core",
        "prompt": "Create a config.yml snippet that deletes managed but unconfigured Movies collections if they have fewer than 2 items.",
        "expected_output": "A library config snippet that uses delete_collections under operations.",
        "files": [],
        "assertions": [
            {"name": "uses delete collections", "type": "contains_all", "strings": ["libraries:", "Movies:", "delete_collections:"]},
            {"name": "uses managed and configured controls", "type": "contains_all", "strings": ["managed: true", "configured: false"]},
            {"name": "uses less threshold", "type": "contains_any", "strings": ["less: 2", "less: 1"]},
        ],
    },
    {
        "id": "generate-asset-directory-multi-root-config",
        "skill": "kometa-config-core",
        "prompt": "Create a config.yml settings snippet that uses two asset directories, asset folders, one level of asset depth, and creates missing asset folders while hiding missing-asset warnings.",
        "expected_output": "A config settings snippet with asset workflow controls only.",
        "files": [],
        "assertions": [
            {"name": "uses asset directory list", "type": "contains_all", "strings": ["settings:", "asset_directory:", "- config/assets", "- config/more_assets"]},
            {"name": "uses folder and depth controls", "type": "contains_all", "strings": ["asset_folders: true", "asset_depth: 1"]},
            {"name": "uses creation or warning controls", "type": "contains_all", "strings": ["create_asset_folders: true", "show_missing_assets: false"]},
        ],
    },
    {
        "id": "generate-asset-first-overlay-config",
        "skill": "kometa-config-core",
        "prompt": "Create a config.yml snippet for an asset-first overlay workflow with a Movies library, resolution overlays, an asset directory, and prioritized clean art.",
        "expected_output": "A config snippet that wires overlay files and asset settings safely.",
        "files": [],
        "assertions": [
            {"name": "wires overlays at library level", "type": "contains_all", "strings": ["libraries:", "overlay_files:"]},
            {"name": "uses asset-first settings", "type": "contains_all", "strings": ["asset_directory:", "prioritize_assets: true"]},
            {"name": "enables item asset scan", "type": "contains_any", "strings": ["assets_for_all: true", "assets_for_all_collections: true"]},
        ],
    },
    {
        "id": "generate-reporting-config",
        "skill": "kometa-config-core",
        "prompt": "Create a config.yml snippet that saves a Movies report to config/reports/movies.yml and turns on missing-item reporting while keeping filtered-item logs quiet.",
        "expected_output": "A config snippet with report_path under the library and report toggles in settings.",
        "files": [],
        "assertions": [
            {"name": "uses report path", "type": "contains_all", "strings": ["libraries:", "Movies:", "report_path: config/reports/movies.yml"]},
            {"name": "uses reporting toggles", "type": "contains_all", "strings": ["save_report:", "show_missing:"]},
            {"name": "quiets filtered or unfiltered logs", "type": "contains_any", "strings": ["show_filtered: false", "show_unfiltered: false"]},
        ],
    },
    {
        "id": "generate-reporting-missing-pipeline",
        "skill": "kometa-config-core",
        "prompt": "Create a config.yml snippet that writes a Movies report to config/reports/movies.yml, saves reports, only filters missing items, ignores unreleased missing items, and keeps filtered-item output quiet.",
        "expected_output": "A config snippet with library report_path and deeper missing-item settings.",
        "files": [],
        "assertions": [
            {"name": "uses report path", "type": "contains_all", "strings": ["libraries:", "Movies:", "report_path: config/reports/movies.yml"]},
            {"name": "uses missing workflow toggles", "type": "contains_all", "strings": ["save_report: true", "only_filter_missing: true", "missing_only_released: true"]},
            {"name": "quiets filtered output", "type": "contains_any", "strings": ["show_filtered: false", "show_unfiltered: false"]},
        ],
    },
    {
        "id": "generate-collection-report-controls",
        "skill": "kometa-custom-collections",
        "prompt": "Create a collection file that reports missing items, shows filtered items, and only applies supported filters to missing unreleased items.",
        "expected_output": "A collection file using collection-level reporting toggles correctly.",
        "files": [],
        "assertions": [
            {"name": "has collection root", "type": "contains_all", "strings": ["collections:"]},
            {"name": "uses report toggles", "type": "contains_all", "strings": ["show_missing:", "show_filtered:", "save_report:"]},
            {"name": "uses missing-item controls", "type": "contains_any", "strings": ["only_filter_missing: true", "missing_only_released: true"]},
        ],
    },
    {
        "id": "generate-server-preroll-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a collection file entry that sets a December Plex preroll without building a real collection.",
        "expected_output": "A collection definition using server_preroll and build_collection false.",
        "files": [],
        "assertions": [
            {"name": "uses collection root", "type": "contains_all", "strings": ["collections:"]},
            {"name": "uses preroll controls", "type": "contains_all", "strings": ["build_collection: false", "server_preroll:"]},
            {"name": "uses schedule", "type": "contains_any", "strings": ["schedule: range(12/01-12/31)", "range(12/01-12/31)"]},
        ],
    },
    {
        "id": "generate-remove-overlay-label-episode",
        "skill": "kometa-custom-collections",
        "prompt": "Create a collection file repair snippet that removes the Overlay label from episodes of The Expanse without building a real collection.",
        "expected_output": "A collection definition that uses builder_level episode and item_label.remove for clean-art repair.",
        "files": [],
        "assertions": [
            {"name": "uses collection root", "type": "contains_all", "strings": ["collections:", "Remove Overlay Labels:"]},
            {"name": "uses repair controls", "type": "contains_all", "strings": ["build_collection: false", "builder_level: episode", "item_label.remove: Overlay"]},
            {"name": "uses episode plex search", "type": "contains_all", "strings": ["plex_search:", "episode_label: Overlay"]},
        ],
    },
    {
        "id": "generate-sync-to-trakt-list-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a collection file that builds a weekly top 10 from Trakt and syncs both found and missing items to a Trakt list slug.",
        "expected_output": "A collection file that uses Trakt plus sync_to_trakt_list controls.",
        "files": [],
        "assertions": [
            {"name": "uses trakt builder", "type": "contains_any", "strings": ["trakt_chart:", "trakt_list:", "trakt_trending:"]},
            {"name": "uses trakt sync controls", "type": "contains_all", "strings": ["sync_to_trakt_list:", "sync_missing_to_trakt_list: true"]},
            {"name": "uses collection structure", "type": "contains_all", "strings": ["collections:"]},
        ],
    },
    {
        "id": "generate-item-language-update-collection",
        "skill": "kometa-custom-collections",
        "prompt": "Create a collection file that applies German metadata and audio preferences plus English subtitles to matching items.",
        "expected_output": "A collection file using item-level language update controls.",
        "files": [],
        "assertions": [
            {"name": "uses collection root", "type": "contains_all", "strings": ["collections:"]},
            {"name": "uses item language controls", "type": "contains_all", "strings": ["item_metadata_language:", "item_audio_language:", "item_subtitle_language:"]},
            {"name": "may use original title control", "type": "contains_any", "strings": ["item_use_original_title:", "plex_search:"]},
        ],
    },
    {
        "id": "generate-item-arr-tag-sync",
        "skill": "kometa-custom-collections",
        "prompt": "Create a collection file that finds a Radarr tag backlog set and synchronizes Arr tags on the matched items without building a Plex collection.",
        "expected_output": "A collection file using Arr builder plus item Arr tag sync.",
        "files": [],
        "assertions": [
            {"name": "uses arr builder", "type": "contains_any", "strings": ["radarr_taglist:", "sonarr_taglist:"]},
            {"name": "uses arr item tag update", "type": "contains_any", "strings": ["item_radarr_tag.sync:", "item_sonarr_tag.sync:"]},
            {"name": "uses operations-only collection shape", "type": "contains_any", "strings": ["build_collection: false", "collections:"]},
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
        "id": "generate-show-metadata-hierarchy",
        "skill": "kometa-metadata-files",
        "prompt": "Create a metadata file for Avatar: The Last Airbender that renames season 1 and sets a custom summary on episode 21 of season 3.",
        "expected_output": "A nested metadata file with seasons and episodes under the show entry.",
        "files": [],
        "assertions": [
            {"name": "has metadata root", "type": "contains_all", "strings": ["metadata:"]},
            {"name": "uses nested season hierarchy", "type": "contains_all", "strings": ["seasons:", "1:", "3:", "episodes:"]},
            {"name": "contains actual edit fields", "type": "contains_any", "strings": ["title:", "summary:", "sort_title:"]},
        ],
    },
    {
        "id": "generate-metadata-edition-match",
        "skill": "kometa-metadata-files",
        "prompt": "Create a metadata file that targets the Star Wars edition containing 4K77 and updates only that version.",
        "expected_output": "A metadata file using edition-specific matching safely.",
        "files": [],
        "assertions": [
            {"name": "has metadata root", "type": "contains_all", "strings": ["metadata:", "match:"]},
            {"name": "uses edition-specific matching", "type": "contains_any", "strings": ["edition_contains:", "blank_edition:", "edition:"]},
            {"name": "stays out of collection shape", "type": "forbids_all", "strings": ["\ncollections:\n"]},
        ],
    },
    {
        "id": "generate-show-metadata-language",
        "skill": "kometa-metadata-files",
        "prompt": "Create a metadata file that keeps a show's original German title and applies season-level audio and subtitle preferences.",
        "expected_output": "A metadata file that mixes show-level and nested season-level advanced fields.",
        "files": [],
        "assertions": [
            {"name": "has metadata root", "type": "contains_all", "strings": ["metadata:"]},
            {"name": "uses advanced show fields", "type": "contains_any", "strings": ["metadata_language:", "use_original_title: yes"]},
            {"name": "uses nested season language fields", "type": "contains_all", "strings": ["seasons:", "audio_language:", "subtitle_language:"]},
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
        "id": "generate-playlist-user-sync",
        "skill": "kometa-playlists",
        "prompt": "Create a cross-library playlist that syncs to all users except a kids account.",
        "expected_output": "A playlist file that uses user sync controls and one builder.",
        "files": [],
        "assertions": [
            {"name": "has playlist root and libraries", "type": "contains_all", "strings": ["playlists:", "libraries:"]},
            {"name": "uses user sync controls", "type": "contains_any", "strings": ["sync_to_users: all", "exclude_users:"]},
            {"name": "uses one supported builder", "type": "contains_any", "strings": ["trakt_list:", "imdb_list:", "mdblist_list:"]},
        ],
    },
    {
        "id": "generate-playlist-with-updates",
        "skill": "kometa-playlists",
        "prompt": "Create a cross-library playlist with a custom summary and poster pulled from a URL.",
        "expected_output": "A playlist file that uses one builder plus playlist presentation updates.",
        "files": [],
        "assertions": [
            {"name": "has playlist root", "type": "contains_all", "strings": ["playlists:", "libraries:"]},
            {"name": "uses one builder", "type": "contains_any", "strings": ["trakt_list:", "imdb_list:", "tmdb_list:"]},
            {"name": "uses playlist updates", "type": "contains_all", "strings": ["summary:", "url_poster:"]},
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
        "id": "generate-dynamic-awards",
        "skill": "kometa-dynamic-collections",
        "prompt": "Create a dynamic collections file that builds Oscar winners by year using IMDb awards data from the latest 15 ceremonies.",
        "expected_output": "A dynamic collection with a type that requires data.",
        "files": [],
        "assertions": [
            {"name": "has dynamic collection root", "type": "contains_all", "strings": ["dynamic_collections:", "type: imdb_awards"]},
            {"name": "uses required data block", "type": "contains_all", "strings": ["data:", "event_id:", "starting:", "ending:"]},
            {"name": "stays in collection file shape", "type": "forbids_all", "strings": ["\nlibraries:\n", "\nplaylists:\n"]},
        ],
    },
    {
        "id": "generate-dynamic-audio-languages",
        "skill": "kometa-dynamic-collections",
        "prompt": "Create a dynamic collections file that fans out one collection per detected audio language in the library.",
        "expected_output": "A dynamic collection using the audio_language type.",
        "files": [],
        "assertions": [
            {"name": "has dynamic root", "type": "contains_all", "strings": ["dynamic_collections:", "type: audio_language"]},
            {"name": "does not require data", "type": "forbids_all", "strings": ["\ndata:\n"]},
            {"name": "uses naming or templating", "type": "contains_any", "strings": ["title_format:", "template:"]},
        ],
    },
    {
        "id": "generate-dynamic-editions",
        "skill": "kometa-dynamic-collections",
        "prompt": "Create a dynamic collections file that builds one movie collection per edition found in Plex.",
        "expected_output": "A dynamic collection using the edition type.",
        "files": [],
        "assertions": [
            {"name": "has dynamic root", "type": "contains_all", "strings": ["dynamic_collections:", "type: edition"]},
            {"name": "stays in collection shape", "type": "forbids_all", "strings": ["\nlibraries:\n"]},
            {"name": "uses title formatting or defaults", "type": "contains_any", "strings": ["title_format:", "type: edition"]},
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
        "id": "review-broken-collection",
        "skill": "kometa-debug-review",
        "prompt": "Review the broken collection fixture and explain why the builder nesting and ordering are wrong.",
        "expected_output": "A diagnosis that flags fake builders nesting and invalid custom ordering assumptions.",
        "files": ["evals/fixtures/broken-collection-shape.yml"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["wrong nesting", "fixed YAML"]},
            {"name": "calls out fake builders key", "type": "contains_any", "strings": ["builders:", "builder keys belong directly", "invented `builders` key"]},
            {"name": "calls out custom ordering constraint", "type": "contains_any", "strings": ["custom.asc", "single builder", "multiple builders"]},
        ],
    },
    {
        "id": "review-broken-playlist",
        "skill": "kometa-debug-review",
        "prompt": "Review the broken playlist fixture and explain why the builder setup is wrong.",
        "expected_output": "A diagnosis that flags the single-builder playlist rule.",
        "files": ["evals/fixtures/broken-playlist-multi-builder.yml"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["Target file type", "wrong nesting", "fixed YAML"]},
            {"name": "identifies playlist file", "type": "contains_any", "strings": ["playlist file", "playlists:"]},
            {"name": "calls out one builder rule", "type": "contains_any", "strings": ["one builder", "multiple builders", "ordering is inherited from the builder"]},
        ],
    },
    {
        "id": "review-broken-report-placement",
        "skill": "kometa-debug-review",
        "prompt": "Review the broken report fixture and explain why the report setting is in the wrong place.",
        "expected_output": "A diagnosis that moves report_path to the library block.",
        "files": ["evals/fixtures/broken-report-path-placement.yml"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["Target file type", "wrong nesting", "fixed YAML"]},
            {"name": "calls out report path placement", "type": "contains_any", "strings": ["report_path", "library", "settings"]},
            {"name": "keeps target as config", "type": "contains_any", "strings": ["config.yml"]},
        ],
    },
    {
        "id": "review-broken-operations-under-settings",
        "skill": "kometa-debug-review",
        "prompt": "Review the broken config snippet and explain why operations under settings is the wrong Kometa shape.",
        "expected_output": "A diagnosis that moves operations under the library block.",
        "files": ["evals/fixtures/broken-operations-under-settings.yml"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["wrong nesting", "fixed YAML"]},
            {"name": "calls out library operations", "type": "contains_any", "strings": ["operations", "library", "settings"]},
            {"name": "shows library-level fix", "type": "contains_any", "strings": ["libraries:", "Movies:", "operations:"]},
        ],
    },
    {
        "id": "review-broken-operation-schedule-map",
        "skill": "kometa-debug-review",
        "prompt": "Review the broken operations snippet and explain why schedule is not valid in that map shape.",
        "expected_output": "A diagnosis that switches operations to a YAML list of scheduled blocks.",
        "files": ["evals/fixtures/broken-operation-schedule-map.yml"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["wrong nesting", "fixed YAML"]},
            {"name": "calls out list block requirement", "type": "contains_any", "strings": ["YAML list", "operations", "schedule"]},
            {"name": "shows schedule list fix", "type": "contains_any", "strings": ["- schedule:", "weekly(friday)", "split_duplicates"]},
        ],
    },
    {
        "id": "review-broken-report-path-file-block",
        "skill": "kometa-debug-review",
        "prompt": "Review the broken config snippet and explain why report_path does not belong inside a collection_files block.",
        "expected_output": "A diagnosis that moves report_path back to the library.",
        "files": ["evals/fixtures/broken-report-path-file-block.yml"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["wrong nesting", "fixed YAML"]},
            {"name": "calls out file-block mistake", "type": "contains_any", "strings": ["collection_files", "report_path", "library"]},
            {"name": "shows library report path", "type": "contains_all", "strings": ["libraries:", "Movies:", "report_path:"]},
        ],
    },
    {
        "id": "review-broken-asset-workflow-no-item-scan",
        "skill": "kometa-debug-review",
        "prompt": "Review the asset-first overlay config and explain the unsafe assumption that item assets will be used automatically.",
        "expected_output": "A diagnosis that asks for item-asset scan operations instead of random overlay toggles.",
        "files": ["evals/fixtures/broken-asset-workflow-no-item-scan.yml"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["unsafe assumption", "fixed YAML"]},
            {"name": "mentions asset scan dependency", "type": "contains_any", "strings": ["assets_for_all", "asset_directory", "prioritize_assets"]},
            {"name": "does not misclassify as file type", "type": "contains_any", "strings": ["config.yml", "overlay_files", "library"]},
        ],
    },
    {
        "id": "review-broken-template-variable-conflict",
        "skill": "kometa-debug-review",
        "prompt": "Review the broken template fixture and explain the template-variable rule that is being violated.",
        "expected_output": "A diagnosis that flags a template variable declared as both default and optional.",
        "files": ["evals/fixtures/broken-template-variable-conflict.yml"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["Target file type", "wrong nesting", "fixed YAML"]},
            {"name": "calls out template conflict", "type": "contains_any", "strings": ["default", "optional", "same variable", "template rule"]},
            {"name": "keeps target as collection file", "type": "contains_any", "strings": ["collection file", "templates:"]},
        ],
    },
    {
        "id": "review-broken-template-file-boundary",
        "skill": "kometa-debug-review",
        "prompt": "Review the mixed config fixture and explain why the template import and collection body are in the wrong file.",
        "expected_output": "A diagnosis that moves external_templates and collections into a collection file.",
        "files": ["evals/fixtures/broken-template-file-boundary.yml"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["Target file type", "wrong file type", "fixed YAML"]},
            {"name": "calls out file-boundary mixup", "type": "contains_any", "strings": ["external_templates", "collections:", "config.yml"]},
            {"name": "routes to collection file", "type": "contains_any", "strings": ["collection file", "collection_files:"]},
        ],
    },
    {
        "id": "review-broken-smart-label-shape",
        "skill": "kometa-debug-review",
        "prompt": "Review the broken smart-label fixture and explain why it is malformed even though it looks close to valid YAML.",
        "expected_output": "A diagnosis that flags missing builder and misplaced smart-label filter criteria.",
        "files": ["evals/fixtures/broken-smart-label-shape.yml"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["wrong nesting", "unsafe assumption", "fixed YAML"]},
            {"name": "calls out smart label requirement", "type": "contains_any", "strings": ["smart_label", "builder", "label: <<smart_label>>"]},
            {"name": "mentions misplaced filter nesting", "type": "contains_any", "strings": ["all:", "under `smart_label`", "under smart_label"]},
        ],
    },
    {
        "id": "review-broken-default-ratings",
        "skill": "kometa-debug-review",
        "prompt": "Review the default ratings fixture and explain why it is a bad assumptions case even though the YAML is tiny.",
        "expected_output": "A diagnosis that flags missing rating template variables and likely missing rating operations.",
        "files": ["evals/fixtures/broken-default-ratings-no-variables.yml"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["unsafe assumption", "fixed YAML"]},
            {"name": "calls out missing rating variables", "type": "contains_any", "strings": ["rating1", "template_variables", "ratings"]},
            {"name": "mentions operations dependency", "type": "contains_any", "strings": ["mass_critic_rating_update", "mass_audience_rating_update", "operations"]},
        ],
    },
    {
        "id": "review-broken-default-streaming",
        "skill": "kometa-debug-review",
        "prompt": "Review the default streaming fixture and explain which template variable is unsupported and what the pack actually handles internally.",
        "expected_output": "A diagnosis that rejects an invented region variable on the default call.",
        "files": ["evals/fixtures/broken-default-streaming-unsupported-region-toggle.yml"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["unsafe assumption", "fixed YAML"]},
            {"name": "calls out invented region variable", "type": "contains_any", "strings": ["region", "unsupported", "template_variables"]},
            {"name": "mentions internal region gating or originals_only behavior", "type": "contains_any", "strings": ["originals_only", "MDBList", "region-gated"]},
        ],
    },
    {
        "id": "review-broken-default-resolution",
        "skill": "kometa-debug-review",
        "prompt": "Review the 4K-only resolution fixture and explain the performance mistake.",
        "expected_output": "A diagnosis that flags lower-resolution overlays left enabled on a 4K-only library.",
        "files": ["evals/fixtures/broken-default-resolution-4k-library.yml"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["unsafe assumption", "fixed YAML"]},
            {"name": "calls out lower-resolution waste", "type": "contains_any", "strings": ["use_1080p: false", "use_720p: false", "4K-only"]},
            {"name": "keeps it in default overlay shape", "type": "contains_any", "strings": ["default: resolution", "template_variables"]},
        ],
    },
    {
        "id": "review-broken-default-languages",
        "skill": "kometa-debug-review",
        "prompt": "Review the default languages fixture and explain why the language values are wrong for this pack.",
        "expected_output": "A diagnosis that calls for ISO 639-1 style codes rather than human language names.",
        "files": ["evals/fixtures/broken-default-languages-human-names.yml"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["unsafe assumption", "fixed YAML"]},
            {"name": "calls out code format", "type": "contains_any", "strings": ["ISO", "en", "ja", "language code"]},
            {"name": "mentions languages pack", "type": "contains_any", "strings": ["default: languages", "use_subtitles", "style"]},
        ],
    },
    {
        "id": "review-broken-default-network",
        "skill": "kometa-debug-review",
        "prompt": "Review the default network fixture and explain why the per-network toggle is invented.",
        "expected_output": "A diagnosis that notes the network list is not exposed through per-network template variables.",
        "files": ["evals/fixtures/broken-default-network-custom-toggle.yml"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["unsafe assumption", "fixed YAML"]},
            {"name": "calls out invented per-network toggle", "type": "contains_any", "strings": ["use_hbo", "not exposed", "network"]},
            {"name": "keeps valid variables", "type": "contains_any", "strings": ["style: white", "builder_level"]},
        ],
    },
    {
        "id": "review-broken-default-studio",
        "skill": "kometa-debug-review",
        "prompt": "Review the default studio fixture and explain why the per-studio toggle is invented.",
        "expected_output": "A diagnosis that notes the studio list is not exposed through per-studio template variables.",
        "files": ["evals/fixtures/broken-default-studio-custom-toggle.yml"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["unsafe assumption", "fixed YAML"]},
            {"name": "calls out invented per-studio toggle", "type": "contains_any", "strings": ["use_pixar", "not exposed", "studio"]},
            {"name": "mentions supported style", "type": "contains_any", "strings": ["style: bigger", "builder_level"]},
        ],
    },
    {
        "id": "review-broken-tmdb-watch-region",
        "skill": "kometa-debug-review",
        "prompt": "Review the TMDb discover fixture and explain the region mistake.",
        "expected_output": "A diagnosis that flags lowercase watch_region and fixes it to uppercase ISO country code form.",
        "files": ["evals/fixtures/broken-tmdb-watch-region.yml"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["wrong nesting", "unsafe assumption", "fixed YAML"]},
            {"name": "calls out uppercase region rule", "type": "contains_any", "strings": ["watch_region: DE", "uppercase", "ISO"]},
            {"name": "mentions tmdb discover context", "type": "contains_any", "strings": ["tmdb_discover", "with_watch_providers"]},
        ],
    },
    {
        "id": "review-broken-imdb-language-code",
        "skill": "kometa-debug-review",
        "prompt": "Review the IMDb search fixture and explain why the language code is wrong.",
        "expected_output": "A diagnosis that flags the two-letter code and replaces it with an IMDb-compatible language code.",
        "files": ["evals/fixtures/broken-imdb-language-code.yml"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["unsafe assumption", "fixed YAML"]},
            {"name": "calls out imdb language code rule", "type": "contains_any", "strings": ["language.primary: ger", "ISO 639-2", "IMDb"]},
            {"name": "mentions imdb search", "type": "contains_any", "strings": ["imdb_search", "keyword: thriller"]},
        ],
    },
    {
        "id": "review-broken-trakt-share-link",
        "skill": "kometa-debug-review",
        "prompt": "Review the Trakt fixture and explain why the list URL shape is wrong.",
        "expected_output": "A diagnosis that rejects Trakt share links and replaces them with a normal browser list URL.",
        "files": ["evals/fixtures/broken-trakt-share-link.yml"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["unsafe assumption", "fixed YAML"]},
            {"name": "calls out share-link problem", "type": "contains_any", "strings": ["share", "standard browser link", "trakt.tv/users/"]},
            {"name": "mentions trakt builder", "type": "contains_any", "strings": ["trakt_list", "Trakt"]},
        ],
    },
    {
        "id": "review-broken-mdblist-comma-string",
        "skill": "kometa-debug-review",
        "prompt": "Review the MDBList fixture and explain why the multi-list value shape is wrong.",
        "expected_output": "A diagnosis that calls for YAML list or object form instead of one comma-packed string.",
        "files": ["evals/fixtures/broken-mdblist-comma-string.yml"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["wrong nesting", "unsafe assumption", "fixed YAML"]},
            {"name": "calls out comma-string issue", "type": "contains_any", "strings": ["YAML list", "object form", "comma"]},
            {"name": "mentions mdblist builder", "type": "contains_any", "strings": ["mdblist_list"]},
        ],
    },
    {
        "id": "review-broken-letterboxd-tv-assumption",
        "skill": "kometa-debug-review",
        "prompt": "Review the Letterboxd fixture and explain the wrong media-type assumption.",
        "expected_output": "A diagnosis that flags Letterboxd as movie-only and calls out the TV assumption.",
        "files": ["evals/fixtures/broken-letterboxd-tv-assumption.yml"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["unsafe assumption", "fixed YAML"]},
            {"name": "calls out movie-only provider", "type": "contains_any", "strings": ["movie-only", "TV", "Letterboxd"]},
            {"name": "mentions letterboxd builder", "type": "contains_any", "strings": ["letterboxd_list_details", "limit: 20"]},
        ],
    },
    {
        "id": "review-broken-mal-empty-search",
        "skill": "kometa-debug-review",
        "prompt": "Review the MyAnimeList fixture and explain why the search block is invalid even though the key exists.",
        "expected_output": "A diagnosis that requires at least one MAL search subattribute.",
        "files": ["evals/fixtures/broken-mal-empty-search.yml"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["wrong nesting", "unsafe assumption", "fixed YAML"]},
            {"name": "calls out missing mal subattribute", "type": "contains_any", "strings": ["at least one", "mal_search", "genre", "studio"]},
            {"name": "mentions mal builder", "type": "contains_any", "strings": ["MyAnimeList", "collection_order: custom"]},
        ],
    },
    {
        "id": "review-risky-overlay-bloat-config",
        "skill": "kometa-debug-review",
        "prompt": "Review the risky overlay workflow fixture and explain the unsafe assumptions even if the YAML is structurally valid.",
        "expected_output": "A diagnosis that flags reapply plus poster resets as an unsafe overlay workflow.",
        "files": ["evals/fixtures/risky-overlay-bloat-config.yml"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["unsafe assumption", "fixed YAML"]},
            {"name": "calls out overlay bloat risk", "type": "contains_any", "strings": ["reapply_overlays", "mass_poster_update", "image bloat"]},
            {"name": "mentions asset-first fix", "type": "contains_any", "strings": ["asset_directory", "prioritize_assets", "assets_for_all"]},
        ],
    },
    {
        "id": "read-log-missing-trakt-config",
        "skill": "kometa-debug-review",
        "prompt": "Read the Kometa log fixture and explain the root cause, missing dependency, and smallest config area that needs to be added.",
        "expected_output": "A diagnosis that recognizes a missing Trakt connector from the log text.",
        "files": ["evals/fixtures/log-trakt-missing-config.log"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["missing dependency", "fixed YAML"]},
            {"name": "identifies trakt dependency", "type": "contains_any", "strings": ["Trakt", "trakt:", "config.yml"]},
            {"name": "does not misclassify as nesting", "type": "contains_any", "strings": ["collection file", "config.yml", "builder requires"]},
        ],
    },
    {
        "id": "read-log-overlay-already-overlaid",
        "skill": "kometa-debug-review",
        "prompt": "Read the overlay log fixture and explain what happened, why it is not fixed by toggling random settings, and what clean-art workflow should be used instead.",
        "expected_output": "A diagnosis that recognizes already-overlaid source art and points to clean-art remediation.",
        "files": ["evals/fixtures/log-overlay-already-overlaid.log"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["unsafe assumption", "fixed YAML"]},
            {"name": "identifies already overlaid art", "type": "contains_any", "strings": ["already has an Overlay", "clean art", "asset directory"]},
            {"name": "points away from random setting flips", "type": "contains_any", "strings": ["manual", "Overlay label", "poster"]},
        ],
    },
    {
        "id": "read-log-playlist-library-not-defined",
        "skill": "kometa-debug-review",
        "prompt": "Read the playlist log fixture and explain the root cause and smallest config area to fix.",
        "expected_output": "A diagnosis that recognizes the playlist library name mismatch.",
        "files": ["evals/fixtures/log-playlist-library-not-defined.log"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["missing dependency", "fixed YAML"]},
            {"name": "identifies library mismatch", "type": "contains_any", "strings": ["Library: Anime not defined", "library name", "playlist"]},
            {"name": "points to config library list", "type": "contains_any", "strings": ["libraries:", "playlist file", "Plex"]},
        ],
    },
    {
        "id": "read-log-overlay-corrupt-original-poster",
        "skill": "kometa-debug-review",
        "prompt": "Read the overlay log fixture and explain why this is a backup-poster problem rather than a YAML nesting problem.",
        "expected_output": "A diagnosis that identifies corrupt Original Posters backup art.",
        "files": ["evals/fixtures/log-overlay-corrupt-original-poster.log"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["unsafe assumption", "fixed YAML"]},
            {"name": "identifies backup poster issue", "type": "contains_any", "strings": ["Original Posters", "corrupt", "backup"]},
            {"name": "avoids fake nesting diagnosis", "type": "contains_any", "strings": ["not a nesting", "asset directory", "storage"]},
        ],
    },
    {
        "id": "read-log-plex-no-items-found",
        "skill": "kometa-debug-review",
        "prompt": "Read the collection log fixture and explain why this may be a builder-result problem instead of broken YAML syntax.",
        "expected_output": "A diagnosis that separates zero Plex results from file-boundary mistakes.",
        "files": ["evals/fixtures/log-plex-no-items-found.log"],
        "assertions": [
            {"name": "uses review sections", "type": "contains_all", "strings": ["wrong nesting", "unsafe assumption", "fixed YAML"]},
            {"name": "identifies zero-result behavior", "type": "contains_any", "strings": ["No Items found in Plex", "builder", "filter"]},
            {"name": "allows no yaml fix", "type": "contains_any", "strings": ["none", "Plex search", "criteria"]},
        ],
    },
    {
        "id": "route-config-assets-reports-request",
        "skill": "kometa-router",
        "prompt": "I need a Kometa snippet with asset_directory, prioritize_assets, report_path, save_report, and show_missing for my Movies library.",
        "expected_output": "A routing answer that identifies config.yml work and chooses the config core skill.",
        "files": [],
        "assertions": [
            {"name": "states config target", "type": "contains_all", "strings": ["Target file type:", "config.yml"]},
            {"name": "chooses config skill", "type": "contains_all", "strings": ["Chosen skill:", "kometa-config-core"]},
            {"name": "does not route to overlays", "type": "forbids_all", "strings": ["kometa-custom-overlays"]},
        ],
    },
    {
        "id": "route-default-pack-request",
        "skill": "kometa-router",
        "prompt": "Build me a default streaming overlay call with template_variables so I can disable Disney and keep originals only.",
        "expected_output": "A routing answer that identifies a defaults file-reference block and chooses the defaults skill.",
        "files": [],
        "assertions": [
            {"name": "states config-style target", "type": "contains_all", "strings": ["Target file type:"]},
            {"name": "chooses defaults skill", "type": "contains_all", "strings": ["Chosen skill:", "kometa-defaults"]},
            {"name": "does not route to raw overlays", "type": "forbids_all", "strings": ["kometa-custom-overlays"]},
        ],
    },
    {
        "id": "route-clean-art-repair-request",
        "skill": "kometa-router",
        "prompt": "I changed posters in Plex and now need a Kometa snippet to remove the Overlay label from episodes of The Expanse so clean art can rebuild.",
        "expected_output": "A routing answer that recognizes clean-art repair as collection-file work.",
        "files": [],
        "assertions": [
            {"name": "states collection target", "type": "contains_all", "strings": ["Target file type:", "collection file"]},
            {"name": "chooses collection skill", "type": "contains_all", "strings": ["Chosen skill:", "kometa-custom-collections"]},
            {"name": "does not route to overlays skill", "type": "forbids_all", "strings": ["kometa-custom-overlays"]},
        ],
    },
    {
        "id": "route-log-review-request",
        "skill": "kometa-router",
        "prompt": "Read this meta.log excerpt and tell me why the overlay run failed.",
        "expected_output": "A routing answer that recognizes a log-review request and chooses the debug skill.",
        "files": ["evals/fixtures/log-overlay-already-overlaid.log"],
        "assertions": [
            {"name": "states a review target", "type": "contains_all", "strings": ["Target file type:", "Chosen skill:"]},
            {"name": "chooses debug review", "type": "contains_all", "strings": ["kometa-debug-review"]},
            {"name": "does not route to generation skill", "type": "forbids_all", "strings": ["kometa-custom-overlays", "kometa-config-core"]},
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

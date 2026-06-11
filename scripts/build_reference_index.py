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
    "config--file-blocks.md": """# Config File Blocks

- Canon: `docs/config/files.md`, `docs/config/playlists.md`

## Location Types

- `file`: one local YAML file
- `folder`: all local YAML files in a directory
- `url`: direct raw YAML URL
- `default`: built-in Kometa default
- `git`: path in Community-Configs
- `repo`: path in a configured custom repo

## Block Attributes

- `template_variables`: pass variables into templates used by that file
- `schedule`: schedule a collection, metadata, or playlist file block
- `asset_directory`: asset path just for that file block

## Hard Rule

- overlay files cannot be individually scheduled; use library `schedule_overlays` instead
""",
    "config--libraries-deep.md": """# Config Libraries Deep

- Canon: `docs/config/libraries.md`

## High-Value Library Attributes

- `collection_files`
- `metadata_files`
- `overlay_files`
- `operations`
- `template_variables`
- `schedule`
- `language`
- `remove_overlays`
- `report_path`

## Practical Rules

- library mapping names should match Plex library names unless `library_name` overrides them
- library `template_variables` flow into every file in that library
- `schedule` at library level gates the whole library run
- `remove_overlays: true` is cleanup behavior, not a normal steady-state default
""",
    "config--operations.md": """# Config Operations

- Canon: `docs/config/operations.md`, `docs/config/libraries.md`

## Core Shape

- `operations:` belongs under a library block in `config.yml`
- one block is fine for steady-state runs
- a YAML list of blocks is valid when each block needs its own `schedule`
- a plain mapping cannot take `schedule`; scheduled operation blocks must be list items

## High-Value Operation Families

- asset scan: `assets_for_all`, `assets_for_all_collections`
- rating and field sync: `mass_audience_rating_update`, `mass_critic_rating_update`, `mass_content_rating_update`, `mass_genre_update`
- title and language sync: `mass_original_title_update`, `mass_originally_available_update`, `mass_imdb_parental_labels`
- poster/background sync: `mass_poster_update`, `mass_background_update`
- cleanup and repair: `split_duplicates`, `delete_collections`
- library export and scale: `metadata_backup`, `plex_bulk_edit_batch_size`
- Arr-wide actions: `radarr_add_all`, `sonarr_add_all`, remove-by-tag operations

## Practical Rules

- item art from the asset directory needs `assets_for_all: true`
- unmanaged collection art needs `assets_for_all_collections: true`
- `mass_poster_update` plus overlays can create image bloat if it resets posters every run
- `metadata_backup` is for generating or maintaining a metadata file, not a collection file
- `delete_collections` is strongest when you combine `managed`, `configured`, and optionally `less`
- external-source mass updates can be rate-limited by service tiers; free runs may need to be spread out
- use `plex_bulk_edit_batch_size` on large libraries when mass operations are heavy
""",
    "config--asset-workflow.md": """# Config Asset Workflow

- Canon: `docs/kometa/guides/assets.md`, `docs/config/settings.md`, `docs/config/operations.md`

## Core Knobs

- `asset_directory`: one path or YAML list of paths
- `asset_folders`: folder-per-item vs flat filenames
- `asset_depth`: how deep Kometa searches under each asset root
- `create_asset_folders`: create missing item folders inside existing asset roots
- `prioritize_assets`: use assets as the clean-art source of truth
- `show_missing_assets`: quiet missing-art warnings when wanted

## Hard Rules

- movie and show item assets require media to live in individual folders
- collection assets use the collection mapping name unless `name_mapping` overrides it
- Kometa can create item folders inside an asset root, but not the asset root itself
- container or remote runs need the asset path mounted and visible to Kometa

## Workflow Rules

- item assets need `assets_for_all: true`
- unmanaged collection assets need `assets_for_all_collections: true`
- asset-first overlays are the safest poster workflow because the asset becomes the clean-art source
- if assets never apply, check folder names before changing random overlay settings
""",
    "config--reports.md": """# Config Reports

- Canon: `docs/config/libraries.md`, `docs/config/settings.md`, `docs/files/settings.md`

## Reporting Levers

- `report_path`: library-level destination for the YAML report file
- `save_report`: whether missing, added, removed, and filtered report data is written
- `show_missing`: print missing items during runs
- `show_filtered`: print items removed by filters
- `show_unfiltered`: print items that survived filtering
- `only_filter_missing`: only apply supported filters to missing-item handling
- `missing_only_released`: exclude unreleased items from missing handling

## Practical Rules

- keep `report_path` under the library, not under root `settings:`
- `save_report` and `show_missing` can be expensive on big libraries
- collection and playlist definitions can override reporting toggles, but not `report_path`
- file blocks cannot take `report_path`
- use `only_filter_missing` when filters should gate Radarr/Sonarr missing-item pushes rather than the built collection itself
""",
    "defaults--core.md": """# Defaults Core

- Scope: built-in `default:` references only
- Canon: `docs/defaults/guide.md`, `docs/defaults/collections.md`, `docs/defaults/playlist.md`

## Use Defaults When

- user wants built-in collection, overlay, or playlist packs
- user wants to toggle built-in keys on or off
- user wants shared `template_variables` without writing custom files

## Hard Rules

- call defaults from `collection_files`, `overlay_files`, or `playlist_files`
- `template_variables` in this style are for defaults; custom files do not gain this behavior automatically
- per-key variables like `use_top` or `visible_library_top` target one key
- file-wide variables like `collection_order` or `schedule` affect the whole default file

## Good Default Questions

- Is the user customizing one built-in key or the whole pack?
- Does the user actually need a custom collection/overlay file instead?
- Does the target belong under a library block or root `playlist_files`?
""",
    "defaults--collections-deep.md": """# Default Collections Deep

- Canon: `docs/defaults/guide.md`, `docs/defaults/collections.md`

## High-Value Variables

- `use_<key>`: enable or disable one generated collection
- `visible_library_<key>`, `visible_home_<key>`, `visible_shared_<key>`: pin behavior for one key
- `collection_order`: file-wide order override for the default file
- `schedule`: file-wide schedule override for the default file
- `collection_section`: move a default file's sort section
- `use_separator`: toggle separators globally per library or per default call
- `data`: structured file-specific payload for defaults that expose rich tuning

## Separator Rules

- most default collection files use separators
- `use_separator: false` can be set at library level or per default call
- chart and award separators are their own files; other separators usually ride with their file

## Ordering Rules

- defaults often encode `sort_title` through `collection_section`
- changing `collection_section` changes where the whole default section sits in Plex
- use file-wide `collection_order` only when the default explicitly supports it
""",
    "defaults--collection-packs.md": """# Default Collection Packs

- Canon: `docs/defaults/collections.md`, `docs/defaults/movie/seasonal.md`

## Pack Patterns

- collection packs usually generate many keys from one `default:` call
- per-key toggles follow the `use_<key>` pattern
- per-key visibility overrides follow `visible_library_<key>`, `visible_home_<key>`, or `visible_shared_<key>`
- separators are usually part of the same pack flow unless disabled

## Deep Tuning

- `collection_section` repositions the whole pack in Plex sorting
- `use_separator: false` disables separator entries for the pack
- `data` is the rich tuning payload for defaults that support structured input
- `append_data` extends an existing data-driven default instead of replacing it

## Practical Rules

- if the user wants one built-in family with a few toggles, stay in defaults
- if the user wants a builder query the default does not expose, route to a custom collection file
- do not invent `data` keys unless that default page documents them
""",
    "defaults--playlist-deep.md": """# Default Playlist Deep

- Canon: `docs/defaults/playlist.md`

## What It Does

- built-in `default: playlist` creates timeline / universe playlists
- assumes `Movies` and `TV Shows` unless `libraries` is overridden

## High-Value Variables

- `use_<key>`: turn specific built-in playlists on or off
- `libraries`: override the default library names
- `radarr_add_missing`: send missing items to Radarr when the default supports it

## Rules

- this belongs under root `playlist_files:`, not under a library
- this is still a default call, not a custom `playlists:` file
- if the user wants a custom builder or custom naming, route to the playlist skill instead
""",
    "defaults--overlay-packs.md": """# Default Overlay Packs

- Canon: `docs/defaults/overlays.md`, `docs/defaults/overlay_variables.md`

## Pack Patterns

- one default call often generates many overlay keys
- per-key toggles usually follow `use_<key>`
- per-key priority overrides usually follow `weight_<key>`
- shared placement variables often apply across the full pack

## High-Value Packs

- `resolution`: codec, HDR, and edition markers
- `audio_codec`: audio format badges with weight conflicts
- `ratings`: poster ratings that often depend on mass rating operations
- `ribbon` and `streaming`: shared-corner packs where weight matters
- `network`, `studio`, `episode_info`, `runtimes`: show, season, or episode-friendly defaults

## Practical Rules

- use `builder_level` inside `template_variables` for season or episode default overlays
- use `weight_<key>` when multiple generated overlays can fight for the same slot
- use per-key toggles to trim noisy overlays before writing a custom overlay file
- if the user wants arbitrary placement logic or custom selectors, route to a custom overlay file
""",
    "defaults--ratings-pack.md": """# Default Ratings Pack

- Canon: `docs/defaults/overlays/ratings.md`, `docs/kometa/guides/ratings.md`, `docs/config/operations.md`

## High-Value Variables

- `rating1`, `rating2`, `rating3`
- `rating1_image`, `rating2_image`, `rating3_image`
- `horizontal_position`
- `builder_level`
- per-rating style overrides like `rating1_horizontal_offset`

## Hard Rules

- this pack needs explicit template variables or it will not apply overlays
- it reads ratings already stored in Plex; it does not fetch them directly
- matching `mass_*_rating_update` operations are usually required for meaningful output
- episode ratings need `builder_level: episode` plus episode rating operations
""",
    "defaults--streaming-pack.md": """# Default Streaming Pack

- Canon: `docs/defaults/overlays/streaming.md`

## High-Value Variables

- `originals_only`
- `use_<service>`
- `weight_<service>`
- shared overlay placement variables

## Practical Rules

- `originals_only: true` switches the source to Kometa-maintained MDBLists
- without `originals_only`, the pack uses TMDb discover data
- regional service availability is baked into the pack and some keys are region-gated
- use `weight_<service>` when multiple streaming overlays can compete for one slot
""",
    "defaults--resolution-pack.md": """# Default Resolution Pack

- Canon: `docs/defaults/overlays/resolution.md`

## High-Value Variables

- `use_1080p`, `use_720p`, `use_576p`, `use_480p`
- `use_dv`, `use_hdr`, `use_hlg`, `use_dvhdrplus`
- edition toggles like `use_extended`, `use_imax`, `use_directors`
- `builder_level`

## Practical Rules

- this pack reads Plex resolution and edition data, not third-party metadata
- on 4K-only libraries, disabling lower-resolution keys can reduce wasted work
- edition overlays rely on Plex edition values or TRaSH-style filenames
- dovetail overlays are internal implementation details, not user-facing switches
""",
    "defaults--languages-pack.md": """# Default Languages Pack

- Canon: `docs/defaults/overlays/languages.md`

## High-Value Variables

- `languages`
- `use_subtitles`
- `style`
- shared placement variables

## Practical Rules

- `languages` should use ISO 639-1 style codes such as `en`, `de`, or `ja`
- `use_subtitles: true` switches the pack from audio-track matching to subtitle-track matching
- `style` selects among round, square, and half variants
- this pack reads track names from Plex/file metadata, so naming quality affects results
""",
    "defaults--network-pack.md": """# Default Network Pack

- Canon: `docs/defaults/overlays/network.md`

## High-Value Variables

- `style`
- `builder_level`
- shared placement variables

## Practical Rules

- valid levels are show, season, and episode
- `style: white` selects the alternate image variant
- the network list is internal to the default and is not exposed through per-network template variables
- use a custom overlay file if the user wants arbitrary include or exclude logic per network
""",
    "defaults--studio-pack.md": """# Default Studio Pack

- Canon: `docs/defaults/overlays/studio.md`

## High-Value Variables

- `style`
- `builder_level`
- `horizontal_align`, `vertical_align`
- `horizontal_offset`, `vertical_offset`

## Practical Rules

- valid levels are movie, show, season, and episode
- `style: bigger` selects the alternate studio image set
- studio names come from Plex metadata and are not exposed as a per-studio toggle list
- use a custom overlay file if the user needs studio-specific filtering or custom assets
""",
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
    "collections--reporting.md": """# Collection Reporting And Reruns

- Canon: `docs/files/settings.md`, `docs/config/settings.md`

## High-Value Definition Toggles

- `save_report`
- `show_missing`
- `show_filtered`
- `show_unfiltered`
- `only_filter_missing`
- `missing_only_released`
- `run_again`
- `build_collection: false`

## Practical Rules

- these settings can live on a collection definition
- `report_path` does not belong here; it belongs in the library config
- `run_again: true` is useful when missing items are sent to Radarr or Sonarr first
- `build_collection: false` is valid when the real goal is labels, Arr actions, or cleanup workflows
""",
    "collections--definition-settings.md": """# Collection Definition Settings Deep

- Canon: `docs/files/settings.md`

## High-Value Long-Tail Controls

- `blank_collection`
- `only_run_on_create`
- `ignore_blank_results`
- `delete_collections_named`
- `changes_webhooks`
- `sync_to_trakt_list`
- `sync_missing_to_trakt_list`
- `tmdb_region`
- `server_preroll`
- `run_again`

## Practical Rules

- `blank_collection: true` is for empty shells or metadata-only definitions
- `build_collection: false` means actions still run even when no Plex collection is created
- `server_preroll` is a collection-file setting used to drive Plex preroll behavior, usually with `build_collection: false`
- `sync_to_trakt_list` mirrors the built result to one Trakt list slug
- `sync_missing_to_trakt_list` extends that mirror to missing items too
- `tmdb_region` only affects the TMDb chart builders that support it
- `ignore_blank_results: true` prevents hard failures on empty builder output
""",
    "collections--smart-label.md": """# Smart Label Collections

- Canon: `docs/files/settings.md`, `docs/files/collections.md`

## What It Does

- Kometa gathers items from a normal builder
- Kometa applies a label matching `<<smart_label>>`
- Kometa then creates a Plex smart collection that searches for that label

## Valid Shapes

- short form: `smart_label: release.desc`
- full form: `smart_label:` with `sort_by` and smart-filter criteria under `all` or `any`

## Practical Rules

- use it when third-party builder results should stay self-updating inside Plex
- keep at least one real builder such as `trakt_list` or `tmdb_list`; `smart_label` is not a standalone source
- extra smart criteria like `unplayed: true` belong under the `smart_label` mapping, not beside it
- do not treat it like manual custom ordering; smart collections sort by smart-filter logic
""",
    "collections--metadata-updates.md": """# Collection Metadata Updates

- Canon: `docs/files/updates.md`

## What These Change

- collection or playlist summary
- collection poster or background
- collection visibility and sort title
- collection labels, modes, and ordering

## High-Value Controls

- `summary`, `trakt_description`, `tmdb_summary`, `tvdb_summary`, `letterboxd_description`
- `url_poster`, `file_poster`, `tmdb_poster`, `tvdb_poster`
- `url_background`, `file_background`, `tmdb_background`, `tvdb_background`
- `sort_title`, `collection_mode`, `collection_order`
- `visible_home`, `visible_library`, `visible_shared`

## Practical Rules

- these are still collection-file settings, not metadata-file edits
- playlists can use summary and artwork updates, but not the full collection-only surface
- asset art still participates in poster/background priority unless `prioritize_assets` changes the order
""",
    "collections--item-updates.md": """# Collection Item Updates

- Canon: `docs/files/item_updates.md`

## High-Value Families

- bulk labels and genres: `item_label`, `item_label.sync`, `item_genre`, `item_genre.sync`
- ratings and locks: `item_audience_rating`, `item_critic_rating`, `item_user_rating`, `item_lock_poster`
- language and title prefs: `item_metadata_language`, `item_audio_language`, `item_subtitle_language`, `item_use_original_title`
- show policies: `item_episode_ordering`, `item_episode_sorting`, `item_keep_episodes`, `item_delete_episodes`, `item_season_display`
- maintenance: `item_assets`, `item_analyze`, `item_refresh`, `item_refresh_delay`

## Practical Rules

- item updates act on items found by the collection builders
- item updates do not work in playlists or overlays
- `item_refresh_delay` only matters with `item_refresh: true`
- show-only item updates should not be suggested for movie libraries
- `non_item_remove_label` is cleanup for items outside the collection that still carry a label
""",
    "collections--arr-settings.md": """# Collection Arr Settings

- Canon: `docs/files/arr.md`, `docs/files/settings.md`

## Two Patterns

- add or manage missing/existing items with `radarr_*` / `sonarr_*`
- edit Arr tags on already-managed items with `item_radarr_tag*` / `item_sonarr_tag*`

## High-Value Controls

- `radarr_add_missing`, `sonarr_add_missing`
- `radarr_add_existing`, `sonarr_add_existing`
- `radarr_folder`, `radarr_quality`, `radarr_tag`, `radarr_search`
- `sonarr_monitor`, `sonarr_quality`, `sonarr_language`, `sonarr_tag`, `sonarr_cutoff_search`
- `item_radarr_tag`, `item_radarr_tag.sync`
- `item_sonarr_tag`, `item_sonarr_tag.sync`

## Practical Rules

- add-missing acts on collection items not yet in Plex
- add-existing acts on collection items already in Plex but not yet in Arr
- item tag edits only affect things that already exist in Arr
- path mapping between Plex and Arr belongs in global/library config, not the collection file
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
    "collections--provider-tmdb-deep.md": """# TMDb Discover Deep

- Canon: `docs/files/builders/tmdb/discover/movie.md`

## High-Value Patterns

- ratings: `vote_average.gte`, `vote_count.gte`
- release windows: `primary_release_date.gte`, `primary_release_date.lte`
- geography: `region`, `with_origin_country`, `with_original_language`
- providers: `with_watch_providers`, `watch_region`, `with_watch_monetization_types`
- discover logic: commas mean AND, pipes mean OR on supported fields

## Practical Rules

- `region` and `watch_region` should use uppercase ISO 3166-1 codes
- `with_watch_providers` is weak without a matching `watch_region`
- keep `sort_by` inside the builder, not at collection root
- use exact numeric IDs when the source field expects IDs rather than names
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
    "collections--provider-trakt-deep.md": """# Trakt Provider Deep

- Canon: `docs/files/builders/trakt/list.md`, `docs/files/builders/trakt/chart.md`, `docs/files/builders/trakt/recommendations.md`

## High-Value Patterns

- `trakt_list`: public or private list URLs in normal browser form
- `trakt_list_details`: same list pull plus description import
- `trakt_chart`: `chart`, `time_period`, `limit`, `years`, `genres`, `languages`
- `trakt_recommendations`: personalized recommendation pulls

## Practical Rules

- private lists require Trakt auth but still use the normal browser URL
- do not use Trakt share links
- `time_period` does not apply to `trending` or `popular` chart types
- `trakt_recommendations` implies a stronger auth dependency than plain public charts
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
    "collections--provider-imdb-deep.md": """# IMDb Search Deep

- Canon: `docs/files/builders/imdb/search.md`

## High-Value Patterns

- interests and keywords: `interests`, `keyword`, `keyword.any`
- list intersection: `list`, `list.any`, `list.not`
- language filters: `language`, `language.primary`
- thresholds: `rating.gte`, `votes.gte`, `runtime.gte`, `popularity.gte`

## Practical Rules

- IMDb language filters use ISO 639-2 codes, not two-letter Plex-style language codes
- IMDb interests accept either the documented key or the interest ID
- for ranked niche collections, pair topic filters with vote or rating floors
- if the query is very complex, ground it against the IMDb search page instead of guessing combinations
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
    "collections--provider-tvdb.md": """# TVDb Collections

- Canon: `docs/files/builders/tvdb/overview.md`, `docs/files/builders/tvdb/list.md`
- Best for: TVDb lists, user lists, and direct TVDb movie/show anchors

## Reliable Patterns

- `tvdb_list`
- `tvdb_list_details`
- `tvdb_show`
- `tvdb_movie`

## Rules

- `sync_mode: sync` plus `collection_order: custom` is the usual list default
- `tvdb_list_details` can import details from the first list
- TVDb list URLs and user-list URLs both work
""",
    "collections--provider-mdblist.md": """# MDBList Collections

- Canon: `docs/files/builders/mdblist/overview.md`, `docs/files/builders/mdblist/list.md`
- Best for: ranked aggregator lists and rich cross-source sort orders

## Reliable Patterns

- `mdblist_list: <url>`
- `mdblist_list` object with `url`, `limit`, and `sort_by`

## Rules

- multiple values are supported only as a YAML list, not a comma string
- use `collection_order: custom` if MDBList sorting should be preserved in Plex
- MDBList freshness can lag behind upstream sites
- external mirrored lists may depend on API-key ownership or public external-list settings
""",
    "collections--provider-mdblist-deep.md": """# MDBList Deep

- Canon: `docs/files/builders/mdblist/list.md`

## High-Value Patterns

- scalar URL form for one list
- object form with `url`, `limit`, and `sort_by`
- YAML list form for multiple lists

## Practical Rules

- do not cram multiple URLs into one comma-separated string
- prefer object form when the user needs limit or sort control
- MDBList ordering is worth preserving with `collection_order: custom`
- call out freshness drift when the user expects real-time parity with upstream sites
""",
    "collections--provider-letterboxd.md": """# Letterboxd Collections

- Canon: `docs/files/builders/letterboxd/overview.md`, `docs/files/builders/letterboxd/list.md`
- Best for: curated movie lists, watched-film pulls, reviewed-film pulls, and owner-note filtering

## Reliable Patterns

- `letterboxd_list`
- `letterboxd_list_details`
- `letterboxd_user_films`
- `letterboxd_user_reviews`

## Rules

- movie-only source
- `limit` is strongly recommended on broad film-search style URLs
- `year`, `rating`, and `note` filters can be applied directly to the builder
- `collection_order: custom` plus `sync_mode: sync` is the safe ranked default
""",
    "collections--provider-letterboxd-deep.md": """# Letterboxd Deep

- Canon: `docs/files/builders/letterboxd/list.md`, `docs/files/builders/letterboxd/user_films.md`, `docs/files/builders/letterboxd/user_reviews.md`

## High-Value Patterns

- `letterboxd_list_details` for curated list URLs plus details
- `year`, `rating`, and `note` filters directly on the builder
- `letterboxd_user_films` and `letterboxd_user_reviews` for account-centric pulls

## Practical Rules

- this provider is movie-only
- broad user-film pulls usually need a `limit`
- `note` is useful when the user tags or annotates films inside Letterboxd
- if the user expects TV support, route away before generating movie-only YAML
""",
    "collections--provider-anime.md": """# Anime Collections

- Canon: `docs/files/builders/anidb/overview.md`, `docs/files/builders/anilist/overview.md`, `docs/files/builders/myanimelist/overview.md`
- Best for: anime-specific discovery, seasonal charts, relation graphs, and user-list workflows

## Provider Selection

- AniDB: IDs, relation graphs, tags, tag names
- AniList: richer search, trends, popular, top rated, studios, user lists, relations
- MyAnimeList: top charts, seasonal lists, search, popularity, and user lists

## Rules

- MyAnimeList config is required for MAL builders
- AniList and MAL chart/search results usually want `sync_mode: sync` plus `collection_order: custom`
- AniDB relation/ID builders are stronger for franchise graph pulls than broad discovery
- MAL search supports AND via commas and OR via pipes on some fields
""",
    "collections--provider-anime-deep.md": """# Anime Provider Deep

- Canon: `docs/files/builders/anidb/relation.md`, `docs/files/builders/anilist/search.md`, `docs/files/builders/myanimelist/search.md`

## Provider Split

- AniDB relation: franchise graph expansion from one AniDB anchor
- AniList search: seasonal, tag, country, source, adult, and popularity-aware discovery
- MyAnimeList search: score, popularity, type, status, genre, studio, and SFW filtering

## Practical Rules

- AniDB relation expects an AniDB ID or AniDB URL, not a title guess
- AniList search can leave `season` or `year` blank for current-season behavior
- MAL search requires at least one subattribute
- MAL genre and studio fields support comma for AND and pipe for OR
""",
    "collections--provider-arr.md": """# Arr Collections

- Canon: `docs/files/builders/radarr/overview.md`, `docs/files/builders/sonarr/overview.md`
- Best for: local Arr-managed subsets, tag-based grouping, and operations-first workflows

## Reliable Patterns

- `radarr_all`
- `radarr_taglist`
- `sonarr_all`
- `sonarr_taglist`

## Rules

- Radarr config is required for Radarr builders
- Sonarr config is required for Sonarr builders
- empty tag values mean “items without tags”
- these builders pair well with `build_collection: false` when the real goal is labeling or Arr actions
""",
    "collections--provider-boxofficemojo.md": """# BoxOfficeMojo Collections

- Canon: `docs/files/builders/boxofficemojo/overview.md`
- Best for: box-office charts and record-style movie collections

## Reliable Patterns

- `mojo_world`
- `mojo_domestic`
- `mojo_international`
- `mojo_all_time`
- `mojo_never`
- `mojo_record`

## Rules

- movie-only source
- these builders are naturally ranked, so `collection_order: custom` is usually right
- some use `year`, some use `chart`; match the builder's documented input shape
""",
    "metadata--matching.md": """# Metadata Matching

- Canon: `docs/files/metadata.md`

## Matching Order Of Preference

- `mapping_id` when the user has a stable TMDb, TVDb, or IMDb identifier
- `match.title` plus `year` when titles are ambiguous
- exact entry name only when ambiguity risk is low

## Movie Match Details

- movie matches support `mapping_id`, `title`, `year`, `edition`, `edition_contains`, `blank_edition`
- use lists for multiple acceptable titles when naming drift exists in Plex

## Show Match Details

- show matches support `mapping_id`, `title`, and `year`
- use `tmdb_show` when a library movie should map to TMDb show metadata

## Safety Rule

- if the user gives a common title with no year or ID, call out ambiguity instead of pretending the match is safe
""",
    "metadata--hierarchy.md": """# Metadata Hierarchy

- Canon: `docs/files/metadata.md`

## Nested Shapes

- show-level edits can contain `seasons:`
- each season block can contain `episodes:`
- music artists can contain `albums:`, which can contain `tracks:`

## Practical Rules

- keep season and episode edits nested under the show entry
- use season numbers or episode numbers where possible
- use track numbers or track titles when appropriate for music
- metadata files edit existing items; they do not build sets of items

## Common Mistakes

- putting `collections:` at top level instead of `metadata:`
- putting season edits at top level
- using builder keys like `tmdb_list` inside metadata files
""",
    "playlists--core.md": """# Playlist Core

- Canon: `docs/files/playlists.md`, `docs/config/playlists.md`

## File Boundary

- custom playlist files use top-level `playlists:`
- config wiring uses root `playlist_files:`
- playlists are not configured inside `libraries:`

## Hard Rules

- one builder per playlist entry
- `libraries` is required
- `sync_to_users`, `exclude_users`, and `delete_playlist` are playlist-level controls
- playlists can use builders, filters, settings, and updates, but still only one builder source per playlist

## Good Uses

- chronological cross-library viewing orders
- named list sync for one or many users
- server-owner plus shared-user sync control
""",
    "playlists--updates.md": """# Playlist Updates

- Canon: `docs/files/updates.md`, `docs/files/playlists.md`

## What Works Well

- `summary`, `trakt_description`, `tmdb_description`, `tvdb_description`, `letterboxd_description`
- `url_poster`, `file_poster`, `tmdb_list_poster`, `tvdb_list_poster`
- `url_background`, `file_background`, `tmdb_background`, `tvdb_background`

## Practical Rules

- playlist files can use these presentation updates while still keeping the one-builder rule
- playlist artwork can also come from the asset directory if naming matches
- do not mix collection-only item updates into playlists
""",
    "dynamic--core.md": """# Dynamic Collections Core

- Canon: `docs/files/dynamic.md`, `docs/files/dynamic_types.md`

## Mental Model

- one `dynamic_collections:` entry fans out into many normal collections
- `type` chooses the source of keys
- optional `data` configures types that need extra input
- generated collections use either the default template for that type or a custom `template`

## Key Vocabulary

- `key`: raw dynamic value, often an ID or source value
- `key_name`: display name after overrides and prefix/suffix cleanup
- `title_format`: final naming template for generated collections

## Best Levers

- `exclude` and `include`: prune what gets generated
- `addons`: merge multiple keys into one parent collection
- `key_name_override`, `remove_prefix`, `remove_suffix`, `title_override`: naming cleanup
- `template_variables`: per-key template tuning, with `default` as a fallback
""",
    "dynamic--types.md": """# Dynamic Types Deep

- Canon: `docs/files/dynamic_types.md`

## High-Value Types

- `tmdb_collection`: build franchise collections from items already in the library
- `tmdb_popular_people`: build actor/person collections from TMDb popular people
- `genre`, `country`, `network`, `decade`, `year`: classic library-driven fan-out
- `imdb_awards`: year-based awards collections with `event_id`, `starting`, and `ending`
- `letterboxd_user_lists`: build collections from one or more Letterboxd users' lists

## Data Rules

- some types do not use `data`
- some types require `data`, often as a number or dictionary
- if the type needs external provider access, call that out before acting like it is self-contained

## Template Rule

- default templates are fine for basic fan-out
- switch to a custom template when the user needs different builders, different sorting, or different metadata updates per generated collection
""",
    "dynamic--library-derived.md": """# Dynamic Library-Derived Types

- Canon: `docs/files/dynamic_types.md`

## High-Value Types

- `genre`
- `country`
- `network`
- `resolution`
- `audio_language`
- `subtitle_language`
- `edition`
- `studio`

## Practical Rules

- these types do not need `data`
- `audio_language` and `subtitle_language` generate one collection per detected language in the library
- `edition` is movie-only and keys come from actual edition values in Plex
- the default templates usually produce smart filters, so call that out if the user expects static ranked collections
""",
    "metadata--advanced-fields.md": """# Metadata Advanced Fields

- Canon: `docs/files/metadata.md`

## High-Value Advanced Edits

- `edition`
- `metadata_language`
- `audio_language`
- `subtitle_language`
- `use_original_title`
- `episode_ordering`
- `episode_sorting`
- `keep_episodes`
- `season_display`
- `credits_detection`

## Practical Rules

- movie matching can use `edition`, `edition_contains`, and `blank_edition`
- number-only mapping names like `9` or `24` should be quoted if they are titles rather than IDs
- show policy fields such as `keep_episodes` and `episode_ordering` belong at the show level
- season language and subtitle preferences belong in nested season blocks when the scope is seasonal
""",
    "templates--core.md": """# Templates Core

- Canon: `docs/files/templates.md`

## Where Templates Apply

- collections
- playlists
- metadata files
- overlay files

## High-Value Controls

- `default`: set fallback values for template variables
- `optional`: drop template-driven attributes when a variable is not provided
- `conditionals`: derive variables from other variables
- `move_prefix`: normalize sorting for collection or playlist names
- `external_templates`: import template definitions from another file

## Hard Rules

- templates cannot nest `template` calls
- `default` and `optional` cannot be used on the same variable
- if a user wants defaults-style `template_variables`, do not confuse that with general templates
""",
    "templates--variables.md": """# Template Variables Deep

- Canon: `docs/files/templates.md`

## Main Controls

- `default`
- `optional`
- `conditionals`
- `move_prefix`

## Hard Rules

- a variable cannot be both `default` and `optional`
- a conditional variable cannot also be declared under `default` or `optional`
- setting a variable to `null` can make it optional per call

## Conditional Matching

- plain key: equals static value or is in the static list
- `.not`: must not equal those values
- `.exists`: tests whether a variable was passed
""",
    "templates--conditionals.md": """# Template Conditionals

- Canon: `docs/files/templates.md`

## Main Controls

- `conditionals`
- `conditions`
- `default`
- `.exists`
- `.not`

## Practical Rules

- each conditional variable gets its own mapping under `conditionals`
- when no `default` exists, the derived variable behaves like an optional variable
- use `.exists: false` when placement or style should change only if a variable was omitted
- do not also declare the same variable under top-level `default` or `optional`
""",
    "templates--external.md": """# External Templates

- Canon: `docs/files/templates.md`, `docs/config/files.md`

## Pattern

- define `templates:` in one file
- import them with `external_templates:`
- call them from collections, playlists, metadata files, or overlays

## Rules

- `external_templates` uses normal file-block mechanics
- imported template names must match exactly
- this is best when multiple files should share one builder or formatting skeleton
""",
    "templates--reuse.md": """# Template Reuse Patterns

- Canon: `docs/files/templates.md`, `docs/config/files.md`

## Preferred Flow

- keep shared `templates:` in one file
- import them with `external_templates:`
- pass only the variables that differ per collection, playlist, metadata entry, or overlay

## Good Uses

- actor or studio collection families
- repeated overlay badge layouts
- shared playlist formatting
- dynamic collection templates with per-key overrides

## Hard Rules

- templates cannot nest another `template` call
- `external_templates` belongs in the same standalone file that uses the imported templates
- defaults-style `template_variables` are not the same thing as template-local `default`, `optional`, or `conditionals`
""",
    "builders--textfile.md": """# Text File Builder

- Canon: `docs/files/builders/textfile/text-file.md`

## What It Accepts

- IMDb IDs or IMDb URLs
- TMDb IDs
- TVDb IDs
- Plex item GUIDs
- typed prefixes like `imdb:`, `tmdb:`, `tvdb:`, `tvdb_season:`, `tvdb_episode:`, `plex:`, `url:`

## Ordering Rules

- `sync_mode: sync` plus `collection_order: custom` preserves text-file order best
- multiple files are concatenated into one logical `text_file` input
- file boundaries do not create separate builder groups

## Show-Part Rules

- `builder_level: season` plus `tvdb_season` targets whole seasons
- `builder_level: episode` plus `tvdb_season` expands to all episodes in that season
- `builder_level: episode` plus `tvdb_episode` targets one specific episode

## Practical Rules

- prefer typed prefixes when mixed library or playlist context would be ambiguous
- use this builder when the source of truth is a hand-curated list, not a live provider query
""",
    "overlays--core.md": """# Overlays Core

- Canon: `docs/files/overlays.md`, `docs/kometa/guides/overlays.md`, `docs/defaults/overlays.md`

## Hard Rules

- `overlays:` appears once at top level in an overlay file
- overlays are computed at the whole-library level
- overlay files that should stack must run in the same Kometa run
- do not schedule overlay files individually; use library `schedule_overlays`

## Runtime Realities

- `reapply_overlays: true` increases runtime and image bloat
- `remove_overlays: true` is for cleanup
- changing poster art outside Kometa can confuse overlay state
- asset directories are the safest source of truth for clean art

## Good Uses

- text overlays
- image overlays
- weighted ribbon/status stacks
- season or episode overlays via `builder_level`
""",
    "overlays--clean-art.md": """# Overlay Clean Art Workflow

- Canon: `docs/kometa/guides/overlays.md`, `docs/kometa/guides/assets.md`, `docs/files/overlays.md`

## Source Of Truth

- safest steady-state workflow: asset directory plus overlays
- with asset art present, Kometa uses that asset as clean art
- without asset art, Kometa backs up clean posters under `config/overlays/LIBRARY_NAME Original Posters/`

## Practical Rules

- to swap artwork after overlays exist, prefer dropping new art into the asset directory
- pair that with `assets_for_all: true` and `prioritize_assets: true`
- `reapply_overlays: true` is a temporary repair knob, not a normal default
- `mass_poster_update` can reset art and trigger fresh overlay uploads, so use carefully around overlays
- if Plex art was changed manually, removing the `Overlay` label from the item can force Kometa to treat it as clean art again
- seasons and episodes often fail because Plex hands back already-overlaid parent art
- corrupt `Original Posters` backups are a storage or backup problem, not a setting-toggle problem
""",
    "logs--reading.md": """# Logs Reading

- Canon: `docs/kometa/logs.md`, `docs/kometa/guides/overlays.md`

## Read In This Order

- version header near the top
- `[CRITICAL]` lines
- `[ERROR]` lines
- `[WARNING]` lines that mention ID conversion or missing source IDs
- relevant item lines immediately above the error

## Common Pattern Mapping

- `trakt_list requires Trakt to be configured`
  - missing connector in `config.yml`
- `Playlist Error: Library: XYZ not defined`
  - wrong Plex library name or missing library reference
- `Plex Error: No Items found in Plex`
  - builder or filter returned zero items; often not a nesting problem
- `Overlay Error: This item's poster already has an Overlay`
  - Plex returned already-overlaid art; manual clean art or asset workflow fix needed
- `cannot identify image file ... Original Posters`
  - clean-art backup is corrupt or unreadable
- `Failed to parse URL`
  - broken builder URL, not missing connector
- `Overlay Update Not Needed`
  - success path, not an error

## Review Output

- classify whether the failure is wrong file type, wrong nesting, missing dependency, or unsafe workflow
- when the log points to config, give the smallest config snippet that would fix it
- when the log is informational or source-data related, say so and avoid fake YAML fixes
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

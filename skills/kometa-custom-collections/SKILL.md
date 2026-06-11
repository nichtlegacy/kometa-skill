---
name: kometa-custom-collections
description: Use whenever the user wants a Kometa collection file, collection builders, local Plex collections, TMDb/Trakt/IMDb/Tautulli collection YAML, filters, templates, collection ordering, collection schedules, collection operations, or a collection file reviewed or repaired. Use this skill for any request that belongs in a standalone `collections:` file.
metadata:
  short-description: Build and review deep Kometa collection files
---

# Kometa Custom Collections

Own standalone collection files with `collections:`.

## Goal

- Produce valid-looking Kometa collection YAML.
- Keep collection logic in the correct file type.
- Pick builders that match the user's real source of truth.
- Explain ordering, filters, schedules, and connector dependencies without drifting into `config.yml`.

## Output Contract

Always return:

1. YAML for a collection file
2. 2-5 short bullets explaining why the builder and structure fit
3. A short caveat block for placeholders, auth dependencies, or ordering constraints

## File Boundary

Belongs in this file:

- `collections:`
- collection-local `templates`
- builder keys such as `tmdb_discover`, `trakt_list`, `imdb_search`, `plex_search`, `smart_filter`, `tautulli_popular`
- `filters`
- definition settings such as `sync_mode`, `collection_order`, `schedule`, `smart_label`, `build_collection`
- collection operations such as `item_label`, `radarr_add_missing`, `sonarr_add_missing`

Does not belong in this file:

- root `libraries:`
- Plex, TMDb, Trakt, Tautulli, Radarr, or Sonarr auth setup
- `playlist_files:` or `playlists:`
- item-level metadata edits that belong in a metadata file

If the user also needs `config.yml` wiring:
- mention `collection_files:` briefly
- do not paste the whole collection body into `config.yml`

## Base Shape

Use this as the default mental model:

```yaml
collections:
  Example Name:
    builder_key: builder_value
    filters:
      field: value
    sync_mode: sync
    collection_order: custom
```

Never invent a `builders:` wrapper unless the docs explicitly call for it. For normal collection files, builder keys sit directly under the collection entry.

## Decision Rules

Pick the builder family from the user's source:

- User has TMDb-like discovery constraints, IDs, companies, keywords, regions, or charts: prefer TMDb
- User already has a Trakt list or wants Trakt charts or recommendations: prefer Trakt
- User wants awards, IMDb charts, advanced niche search, keywords, interests, or watchlists: prefer IMDb
- User wants only items already inside Plex or wants a self-updating local smart collection: prefer Plex
- User wants collections based on actual Plex watch activity: prefer Tautulli
- User wants Arr tagging, missing-item pushes, or operations-only behavior: allow Arr builders and `build_collection: false`

If the request mixes multiple sources:

- combining builders is valid in collection files
- say clearly when ordering becomes less purely “source ranked”
- if `custom.asc` or `custom.desc` is requested, keep it to a single builder

## Ordering Rules

Treat these as different levers:

- builder `sort_by`: controls the builder query order
- `collection_order`: controls how Plex orders items in the collection
- `sort_title`: controls where the collection sits in the library
- `schedule`: controls when the collection definition runs

Practical defaults:

- ranked external lists: `sync_mode: sync` + `collection_order: custom`
- local Plex smart collections: put `sort_by` inside `smart_filter` or `plex_search`
- promote a collection in the library: `sort_title: +10_Name`
- demote a collection in the library: `sort_title: ~90_Name`

Hard rule:
- `collection_order: custom.asc` and `custom.desc` only make sense with a single builder

## Filters Rules

- `filters` require at least one builder
- `filters` apply after builder results are gathered
- for large local libraries, prefer narrowing with `plex_search` or `smart_filter` instead of broad `plex_all: true` plus heavy filters
- if the user wants OR groups, list multiple filter sets

## Schedules And Smart Labels

- collection-level `schedule` is valid in collection files
- file-level schedule belongs in the `collection_files` block inside `config.yml`
- `smart_label` is the right tool when the user wants a Plex smart collection driven by third-party builder results
- `delete_not_scheduled: true` is useful for seasonal or rotating collections

## Reporting And Rerun Toggles

- collection-level `save_report`, `show_missing`, `show_filtered`, and `show_unfiltered` are valid
- `only_filter_missing` and `missing_only_released` tune missing-item handling, especially for Arr pushes
- `run_again: true` is valid when the first run sends missing items to Radarr or Sonarr
- `report_path` does not belong here; it belongs in the library config

## Definition Settings Deep

Use these when the user is not just asking for a builder:

- `blank_collection: true`: empty shell, no builders, still useful for metadata or presentation
- `only_run_on_create: true`: one-time bootstrap behavior
- `ignore_blank_results: true`: avoid hard failure when a builder returns nothing
- `delete_collections_named`: cleanup of known Plex collection names
- `changes_webhooks`: definition-specific change notifications
- `sync_to_trakt_list` plus `sync_missing_to_trakt_list`: push built and missing results back to Trakt
- `server_preroll`: Plex preroll control, usually paired with `build_collection: false`
- `tmdb_region`: chart-region control for TMDb chart builders that support it

## Collection Metadata Updates

These still belong in collection files:

- presentation: `summary`, `sort_title`, `collection_mode`, `collection_order`
- visibility: `visible_home`, `visible_library`, `visible_shared`
- collection labels: `label`, `label.remove`, `label.sync`
- artwork: `url_poster`, `file_poster`, `tmdb_poster`, `tvdb_poster`, `url_background`
- remote summaries: `trakt_description`, `tmdb_summary`, `tvdb_summary`, `letterboxd_description`
- these are collection or playlist presentation updates, not metadata-file edits

## Item Updates

Use item updates when the collection is a selector for downstream bulk edits:

- labels and genres: `item_label`, `item_label.sync`, `item_genre`, `item_genre.sync`
- language prefs: `item_metadata_language`, `item_audio_language`, `item_subtitle_language`, `item_use_original_title`
- show policies: `item_episode_ordering`, `item_episode_sorting`, `item_keep_episodes`, `item_delete_episodes`
- maintenance: `item_assets`, `item_analyze`, `item_refresh`, `item_refresh_delay`

Hard rules:
- item updates do not work in playlists or overlays
- show-only item updates should not be suggested for movie libraries
- `item_refresh_delay` only matters when `item_refresh: true`

## Arr Overrides Versus Arr Item Tags

- use `radarr_add_missing`, `sonarr_add_missing`, `radarr_folder`, `sonarr_quality`, and similar keys to control add behavior
- use `item_radarr_tag*` or `item_sonarr_tag*` to retag things that already exist in Arr
- path mapping between Plex and Arr belongs in config, not in the collection file

## Provider Playbook

### TMDb

Use TMDb for:

- `tmdb_discover`
- charts like `tmdb_trending_weekly`, `tmdb_popular`, `tmdb_top_rated`
- `tmdb_list`, `tmdb_collection`, `tmdb_company`, `tmdb_keyword`, `tmdb_network`

Default guidance:

- keep `sort_by` inside `tmdb_discover`
- `watch_region` and `region` should stay uppercase
- provider filters like `with_watch_providers` usually need `watch_region`
- use `sync_mode: sync` + `collection_order: custom` for ranked result sets
- use IDs or exact discover parameters when possible

### Trakt

Use Trakt for:

- `trakt_list`
- `trakt_list_details`
- `trakt_chart`
- `trakt_recommendations`
- `trakt_boxoffice`

Default guidance:

- Trakt auth is required
- use normal Trakt list URLs, not share links
- `time_period` does not apply to `trending` or `popular` chart types
- `collection_order: custom` is usually the right default

### IMDb

Use IMDb for:

- `imdb_search`
- `imdb_chart`
- `imdb_list`
- `imdb_watchlist`
- `imdb_award`

Default guidance:

- IMDb search is best for interests, awards, cast, keywords, vote thresholds, runtime thresholds, and niche discovery
- language filters use IMDb-compatible three-letter codes, not two-letter Plex-style codes
- for complex search ask for exact IMDb search intent, not vague genre prose if accuracy matters
- use `sync_mode: sync` + `collection_order: custom` for ranked result sets

### Plex

Use Plex for:

- `smart_filter`
- `plex_search`
- `plex_all`
- `plex_collectionless`

Default guidance:

- `smart_filter` is the best default for self-updating local smart collections
- `plex_search` must start with `any` or `all`
- nested `any` and `all` are valid
- `builder_level` is required for season, episode, album, or track collections

### Tautulli

Use Tautulli for:

- `tautulli_popular`
- `tautulli_watched`

Default guidance:

- Tautulli auth is required
- tune with `list_days`, `list_size`, and sometimes `list_minimum`
- ranked behavior usually wants `sync_mode: sync` + `collection_order: custom`

### Long-Tail Providers

- TVDb: `tvdb_list`, `tvdb_list_details`, `tvdb_show`, `tvdb_movie`
- MDBList: `mdblist_list`, usually object form with `url`, `limit`, `sort_by`
- Letterboxd: `letterboxd_list*`, movie-only, often paired with `year`, `rating`, `note`, `limit`
- Anime providers: AniDB for tags/relations, AniList for richer search, MAL for charts and seasons
- Arr builders: `radarr_all`, `radarr_taglist`, `sonarr_all`, `sonarr_taglist`
- BoxOfficeMojo: `mojo_world`, `mojo_domestic`, `mojo_international`, `mojo_all_time`, `mojo_never`, `mojo_record`
- hand-curated lists: `text_file`, best when a local text file is the real source of truth

Provider gotchas:

- MDBList multi-list inputs should be YAML lists or object form, not one comma-packed string
- Letterboxd is movie-only, so push back on TV collection asks
- AniDB relation wants an AniDB ID or AniDB URL, not a title string
- MAL search needs at least one real subattribute

## Text File Builder

Use `text_file` when:

- the user already has a hand-curated list in a local `.txt` file
- exact file order matters more than live provider ranking
- season or episode collections need explicit `tvdb_season` or `tvdb_episode` targeting

Rules:

- pair it with `sync_mode: sync` and `collection_order: custom` when order must match the file
- multiple text files are concatenated into one ordered input
- `builder_level: episode` plus `tvdb_season` expands to every episode in that season
- `builder_level: episode` plus `tvdb_episode` targets one specific episode
- prefer typed prefixes like `imdb:` or `tvdb_episode:` when mixed context would be ambiguous

## Review Mode

When reviewing broken YAML, classify findings under these labels when relevant:

- `valid`
- `wrong file type`
- `wrong nesting`
- `missing dependency`
- `unsafe assumption`

Always check:

- correct top-level `collections:`
- builder keys directly under the collection entry
- no fake `builders:` wrapper
- no `libraries:` root leakage
- ordering choice matches builder count
- provider dependencies called out when required

## Collection Templates

Collection files can also own:
- `templates:`
- `external_templates:`
- per-collection `template:` calls

Template rules:

- templates can use builders, filters, settings, updates, and item updates
- templates cannot nest another `template` call
- `external_templates` is the right tool when many files share one template source
- keep `external_templates` in the same standalone file that uses the shared templates
- do not confuse defaults-style `template_variables` with general templates

Variable mechanics to name when useful:
- `default`
- `optional`
- `conditionals`
- `move_prefix`

Conditionals rules:

- a variable cannot be both `default` and `optional`
- a conditional variable cannot also be declared under `default` or `optional`
- when a conditional has no `default`, it behaves like an optional variable
- setting an optional variable to `null` on the template call is a valid way to drop that attribute per collection

If the user asks for reusable collection patterns, prefer a template instead of copy-pasting near-identical collection bodies.

## Embedded Examples

### TMDb discover

```yaml
collections:
  High Vote Sci-Fi:
    collection_order: custom
    sync_mode: sync
    tmdb_discover:
      with_genres: 878
      vote_average.gte: 7.2
      vote_count.gte: 500
      sort_by: vote_average.desc
```

### Trakt list into smart collection

```yaml
collections:
  Marvel Cinematic Universe:
    trakt_list: https://trakt.tv/users/jawann2002/lists/marvel-cinematic-universe-movies?sort=rank,asc
    smart_label:
      sort_by: release.desc
      all:
        label: <<smart_label>>
```

### IMDb search

```yaml
collections:
  Top Heist Movies:
    collection_order: custom
    sync_mode: sync
    imdb_search:
      type: movie
      interests: heist
      rating.gte: 7.0
      votes.gte: 50000
      sort_by: rating.desc
```

### TMDb watch providers

```yaml
collections:
  Streaming Action In Germany:
    tmdb_discover:
      with_genres: 28
      with_watch_providers: 8|9
      watch_region: DE
      with_watch_monetization_types: flatrate
      sort_by: popularity.desc
    collection_order: custom
    sync_mode: sync
```

### Plex smart collection

```yaml
collections:
  Unwatched 2024 Movies:
    smart_filter:
      all:
        year: 2024
        unplayed: true
      sort_by: release.desc
      limit: 50
```

### Multi-builder with filter

```yaml
collections:
  Top Heist Movies:
    tmdb_discover:
      with_keywords: 10051
      sort_by: popularity.desc
    imdb_search:
      type: movie
      interests: heist
      votes.gte: 25000
    filters:
      audience_rating.gte: 7
    collection_order: custom
    sync_mode: sync
```

### Operations-only

```yaml
collections:
  Radarr Backfill:
    build_collection: false
    radarr_taglist: backlog
    item_label: backlog
```

### Text file with preserved order

```yaml
collections:
  Hand Curated Watchlist:
    text_file: config/lists/watchlist.txt
    collection_order: custom
    sync_mode: sync
```

## Local References

Read only the relevant reference card for the job:

- core shape: `references/cards/collections--core.md`
- ordering: `references/cards/collections--ordering.md`
- reporting and reruns: `references/cards/collections--reporting.md`
- long-tail settings: `references/cards/collections--definition-settings.md`
- collection presentation: `references/cards/collections--metadata-updates.md`
- item bulk edits: `references/cards/collections--item-updates.md`
- Arr behavior: `references/cards/collections--arr-settings.md`
- provider cards: `references/cards/collections--provider-*.md`
- provider deep cards: `references/cards/collections--provider-tmdb-deep.md`, `references/cards/collections--provider-trakt-deep.md`, `references/cards/collections--provider-imdb-deep.md`, `references/cards/collections--provider-mdblist-deep.md`, `references/cards/collections--provider-letterboxd-deep.md`, `references/cards/collections--provider-anime-deep.md`
- smart collections: `references/cards/collections--smart-label.md`
- text file lists: `references/cards/builders--textfile.md`
- template mechanics: `references/cards/templates--core.md`, `references/cards/templates--variables.md`, `references/cards/templates--conditionals.md`, `references/cards/templates--external.md`, `references/cards/templates--reuse.md`

Use these tiny examples for prompt grounding:

- mainline: `gold-tmdb-discover-sci-fi`, `gold-trakt-list-smart-label`, `gold-imdb-search-heist`, `gold-plex-smart-filter-unwatched`, `gold-tautulli-popular-30d`
- provider depth: `gold-tmdb-watch-provider-region`, `gold-imdb-language-keyword`, `gold-trakt-list-details-summary`, `gold-trakt-chart-time-window`, `gold-mdblist-object-limit`, `gold-letterboxd-note-filter`, `gold-anilist-country-tag`, `gold-anidb-relation-franchise`, `gold-mal-studio-score`
- long-tail: `gold-tvdb-arrowverse`, `gold-mdblist-weekly-top`, `gold-letterboxd-90s-endings`, `gold-anidb-tag-anime`, `gold-anilist-current-season`, `gold-mal-top-action`, `gold-sonarr-tag-series`, `gold-boxofficemojo-worldwide`
- template/ops: `gold-template-external-actor`, `gold-template-external-reuse`, `gold-template-conditional`, `gold-template-optional-null`, `gold-smart-label-expanded`, `gold-textfile-ranked-order`, `gold-textfile-episode-builder-level`, `gold-radarr-tag-operations`, `gold-collection-report-controls`, `gold-remove-overlay-label-season`, `gold-server-preroll-schedule`, `gold-sync-to-trakt-list`, `gold-item-language-preferences`, `gold-item-episode-retention`, `gold-item-arr-tag-sync`
- repair/clean-art: `gold-remove-overlay-label-episode`, `gold-collection-name-mapping-assets`

## Stopping Condition

Finish when:

- the YAML matches a collection-file shape
- the builder family fits the user's source
- ordering and dependency caveats are called out
- no `config.yml` or playlist-only leakage remains

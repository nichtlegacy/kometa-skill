from __future__ import annotations

import json
import re
from pathlib import Path

from _common import COMMUNITY_CURATED_ROOT, COMMUNITY_FULL_ROOT, GOLD_EXAMPLES_ROOT, OFFICIAL_EXAMPLES_ROOT, RAW_LATEST, ensure_dir, list_files, safe_read_text, slugify, write_json, write_text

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
    "plex-smart-filter": [r"\bsmart_filter:\b"],
    "smart-label": [r"\bsmart_label:\b"],
    "tautulli-builder": [r"\btautulli_"],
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

GOLD_SNIPPETS = [
    {
        "name": "gold-config-minimal",
        "kind": "official-gold",
        "source_path": "json-schema/prototype_config.yml",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/json-schema/prototype_config.yml",
        "tags": ["config-minimal", "library-wiring"],
        "content": """libraries:
  Movies:
    collection_files:
      - file: config/collections/movies.yml
settings:
  cache: true
plex:
  url: http://plex:32400
  token: PLEX_TOKEN_HERE
tmdb:
  apikey: TMDB_API_KEY_HERE
""",
    },
    {
        "name": "gold-library-wiring",
        "kind": "community-gold",
        "source_path": "0x5f3/_config.yml",
        "source_url": "https://raw.githubusercontent.com/Kometa-Team/Community-Configs/master/0x5f3/_config.yml",
        "author": "0x5f3",
        "tags": ["library-wiring"],
        "content": """libraries:
  Movies:
    collection_files:
      - file: config/collections/movies.yml
    metadata_files:
      - file: config/metadata/movies.yml
    overlay_files:
      - default: resolution
playlist_files:
  - file: config/playlists/shared.yml
""",
    },
    {
        "name": "gold-default-resolution-call",
        "kind": "community-gold",
        "source_path": "BSM-Elf/config_with_full_overlays.yml",
        "source_url": "https://raw.githubusercontent.com/Kometa-Team/Community-Configs/master/BSM-Elf/config_with_full_overlays.yml",
        "author": "BSM-Elf",
        "tags": ["default-overlay", "resolution-overlay"],
        "content": """overlay_files:
  - default: resolution
    template_variables:
      use_edition: false
      horizontal_align: left
      vertical_align: top
      back_color: "#00000000"
""",
    },
    {
        "name": "gold-default-ratings-episode-call",
        "kind": "official-gold",
        "source_path": "docs/defaults/overlays.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/defaults/overlays.md",
        "tags": ["default-overlay", "ratings-overlay", "builder-level"],
        "content": """overlay_files:
  - default: ratings
    template_variables:
      rating1: critic
      rating1_image: imdb
      builder_level: episode
""",
    },
    {
        "name": "gold-default-ribbon-priority-call",
        "kind": "official-gold",
        "source_path": "docs/defaults/overlays/ribbon.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/defaults/overlays/ribbon.md",
        "tags": ["default-overlay", "ribbon-overlay"],
        "content": """overlay_files:
  - default: ribbon
    template_variables:
      weight_IMDB: 200
      use_common: false
""",
    },
    {
        "name": "gold-default-streaming-originals-call",
        "kind": "official-gold",
        "source_path": "docs/defaults/overlays/streaming.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/defaults/overlays/streaming.md",
        "tags": ["default-overlay", "streaming-overlay"],
        "content": """overlay_files:
  - default: streaming
    template_variables:
      originals_only: true
      use_disney: false
      weight_amazon: 170
""",
    },
    {
        "name": "gold-default-resolution-4k-library-call",
        "kind": "official-gold",
        "source_path": "docs/defaults/overlays/resolution.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/defaults/overlays/resolution.md",
        "tags": ["default-overlay", "resolution-overlay"],
        "content": """overlay_files:
  - default: resolution
    template_variables:
      use_1080p: false
      use_720p: false
      use_576p: false
      use_480p: false
""",
    },
    {
        "name": "gold-default-languages-subtitles-call",
        "kind": "official-gold",
        "source_path": "docs/defaults/overlays/languages.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/defaults/overlays/languages.md",
        "tags": ["default-overlay", "language-overlay"],
        "content": """overlay_files:
  - default: languages
    template_variables:
      languages:
        - en
        - ja
      use_subtitles: true
      style: square
""",
    },
    {
        "name": "gold-default-network-episode-white-call",
        "kind": "official-gold",
        "source_path": "docs/defaults/overlays/network.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/defaults/overlays/network.md",
        "tags": ["default-overlay", "network-overlay", "builder-level"],
        "content": """overlay_files:
  - default: network
    template_variables:
      style: white
      vertical_offset: 390
      builder_level: episode
""",
    },
    {
        "name": "gold-default-studio-bigger-season-call",
        "kind": "official-gold",
        "source_path": "docs/defaults/overlays/studio.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/defaults/overlays/studio.md",
        "tags": ["default-overlay", "studio-overlay", "builder-level"],
        "content": """overlay_files:
  - default: studio
    template_variables:
      builder_level: season
      style: bigger
      vertical_align: bottom
      horizontal_align: left
""",
    },
    {
        "name": "gold-default-seasonal-data-call",
        "kind": "official-gold",
        "source_path": "docs/defaults/movie/seasonal.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/defaults/movie/seasonal.md",
        "tags": ["default-collection", "seasonal-default"],
        "content": """collection_files:
  - default: seasonal
    template_variables:
      use_separator: false
      use_independence: false
      schedule_valentine: range(02/10-02/15)
""",
    },
    {
        "name": "gold-custom-year-overlay",
        "kind": "community-gold",
        "source_path": "Adam-Pope/Movies/overlay_years.yml",
        "source_url": "https://raw.githubusercontent.com/Kometa-Team/Community-Configs/master/Adam-Pope/Movies/overlay_years.yml",
        "author": "Adam-Pope",
        "tags": ["custom-text-overlay"],
        "content": """overlays:
  year:
    overlay:
      name: text(<<originally_available[%Y]>>)
      horizontal_align: left
      vertical_align: top
      font_size: 63
      back_color: "#00000099"
    plex_all: true
""",
    },
    {
        "name": "gold-custom-resolution-overlay",
        "kind": "community-gold",
        "source_path": "Magic815/resolution.yml",
        "source_url": "https://raw.githubusercontent.com/Kometa-Team/Community-Configs/master/Magic815/resolution.yml",
        "author": "Magic815",
        "tags": ["custom-image-overlay", "resolution-overlay"],
        "content": """overlays:
  4K:
    template:
      - name: Resolution
        weight: 100
        opt1: 4k
    plex_search:
      any:
        resolution.regex: '(?i)2160|4k'
""",
    },
    {
        "name": "gold-trakt-trending-collection",
        "kind": "community-gold",
        "source_path": "Buzzie/Movies/config/collections/Trakt.yml",
        "source_url": "https://raw.githubusercontent.com/Kometa-Team/Community-Configs/master/Buzzie/Movies/config/collections/Trakt.yml",
        "author": "Buzzie",
        "tags": ["trakt-builder"],
        "content": """collections:
  Most Watched This Week:
    trakt_watched_weekly: 100
    sync_mode: sync
    collection_order: custom
    schedule:
      - weekly(sunday)
""",
    },
    {
        "name": "gold-trakt-list-details-summary",
        "kind": "official-gold",
        "source_path": "docs/files/builders/trakt/list.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/builders/trakt/list.md",
        "tags": ["trakt-builder", "collection-ordering"],
        "content": """collections:
  Reddit Top 250:
    trakt_list_details: https://trakt.tv/users/jaygreene/lists/reddit-top-250-2019-edition
    collection_order: custom
    sync_mode: sync
""",
    },
    {
        "name": "gold-trakt-chart-time-window",
        "kind": "official-gold",
        "source_path": "docs/files/builders/trakt/chart.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/builders/trakt/chart.md",
        "tags": ["trakt-builder", "collection-ordering"],
        "content": """collections:
  Monthly Popular Sci-Fi:
    trakt_chart:
      chart: watched
      time_period: monthly
      genres: science-fiction
      limit: 25
    collection_order: custom
    sync_mode: sync
""",
    },
    {
        "name": "gold-dynamic-region",
        "kind": "community-gold",
        "source_path": "Adam-Pope/Movies/regions.yml",
        "source_url": "https://raw.githubusercontent.com/Kometa-Team/Community-Configs/master/Adam-Pope/Movies/regions.yml",
        "author": "Adam-Pope",
        "tags": ["dynamic-collection"],
        "content": """dynamic_collections:
  Region:
    type: country
    title_format: <<key_name>>
    other_name: Other Regions
    template:
      - smart_filter
      - shared
""",
    },
    {
        "name": "gold-metadata-match",
        "kind": "community-gold",
        "source_path": "Draper/Metadata/Seasons.yml",
        "source_url": "https://raw.githubusercontent.com/Kometa-Team/Community-Configs/master/Draper/Metadata/Seasons.yml",
        "author": "Draper",
        "tags": ["metadata-match-edit"],
        "content": """metadata:
  Fall 2024 Season:
    episode_ordering: tvdb_aired
    episode_sorting: newest
    metadata_language: default
    url_poster: https://example.com/fall-2024.jpg
""",
    },
    {
        "name": "gold-cross-library-playlist",
        "kind": "community-gold",
        "source_path": "charles15/playlists.yml",
        "source_url": "https://raw.githubusercontent.com/Kometa-Team/Community-Configs/master/charles15/playlists.yml",
        "author": "charles15",
        "tags": ["playlist-cross-library"],
        "content": """playlists:
  Marvel Cinematic Universe:
    sync_to_users: all
    sync_mode: sync
    libraries: Movies, TV Shows
    trakt_list: https://trakt.tv/users/donxy/lists/marvel-cinematic-universe?sort=rank,asc
""",
    },
    {
        "name": "gold-tmdb-discover-sci-fi",
        "kind": "official-gold",
        "source_path": "docs/files/builders/tmdb/discover/movie.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/builders/tmdb/discover/movie.md",
        "tags": ["tmdb-builder", "collection-ordering"],
        "content": """collections:
  High Vote Sci-Fi:
    collection_order: custom
    sync_mode: sync
    tmdb_discover:
      with_genres: 878
      vote_average.gte: 7.2
      vote_count.gte: 500
      sort_by: vote_average.desc
""",
    },
    {
        "name": "gold-tmdb-country-crime",
        "kind": "official-gold",
        "source_path": "docs/files/builders/tmdb/discover/movie.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/builders/tmdb/discover/movie.md",
        "tags": ["tmdb-builder"],
        "content": """collections:
  German Crime Movies:
    collection_order: custom
    sync_mode: sync
    tmdb_discover:
      with_origin_country: DE
      with_genres: 80
      sort_by: popularity.desc
""",
    },
    {
        "name": "gold-tmdb-watch-provider-region",
        "kind": "official-gold",
        "source_path": "docs/files/builders/tmdb/discover/movie.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/builders/tmdb/discover/movie.md",
        "tags": ["tmdb-builder", "collection-ordering"],
        "content": """collections:
  Streaming Action In Germany:
    tmdb_discover:
      with_genres: 28
      with_watch_providers: 8|9
      watch_region: DE
      with_watch_monetization_types: flatrate
      sort_by: popularity.desc
    collection_order: custom
    sync_mode: sync
""",
    },
    {
        "name": "gold-trakt-list-smart-label",
        "kind": "official-gold",
        "source_path": "docs/files/settings.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/settings.md",
        "tags": ["trakt-builder", "smart-label", "collection-ordering"],
        "content": """collections:
  Marvel Cinematic Universe:
    trakt_list: https://trakt.tv/users/jawann2002/lists/marvel-cinematic-universe-movies?sort=rank,asc
    smart_label:
      sort_by: release.desc
      all:
        label: <<smart_label>>
""",
    },
    {
        "name": "gold-imdb-search-heist",
        "kind": "official-gold",
        "source_path": "docs/files/builders/imdb/search.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/builders/imdb/search.md",
        "tags": ["imdb-builder", "collection-ordering"],
        "content": """collections:
  Top Heist Movies:
    collection_order: custom
    sync_mode: sync
    imdb_search:
      type: movie
      interests: heist
      rating.gte: 7.0
      votes.gte: 50000
      sort_by: rating.desc
""",
    },
    {
        "name": "gold-imdb-language-keyword",
        "kind": "official-gold",
        "source_path": "docs/files/builders/imdb/search.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/builders/imdb/search.md",
        "tags": ["imdb-builder", "collection-ordering"],
        "content": """collections:
  German Crime Thrillers:
    imdb_search:
      type: movie
      keyword: thriller
      language.primary: ger
      rating.gte: 6.5
      votes.gte: 10000
      sort_by: rating.desc
    collection_order: custom
    sync_mode: sync
""",
    },
    {
        "name": "gold-plex-smart-filter-unwatched",
        "kind": "official-gold",
        "source_path": "docs/files/builders/plex/overview.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/builders/plex/overview.md",
        "tags": ["plex-smart-filter", "collection-ordering"],
        "content": """collections:
  Unwatched 2024 Movies:
    smart_filter:
      all:
        year: 2024
        unplayed: true
      sort_by: release.desc
      limit: 50
""",
    },
    {
        "name": "gold-plex-search-nolan-4k",
        "kind": "official-gold",
        "source_path": "docs/files/builders/plex/search.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/builders/plex/search.md",
        "tags": ["plex-search-builder", "collection-ordering"],
        "content": """collections:
  Christopher Nolan 4K:
    plex_search:
      all:
        director: Christopher Nolan
        resolution: 4K
      sort_by: title.asc
""",
    },
    {
        "name": "gold-tautulli-popular-30d",
        "kind": "official-gold",
        "source_path": "docs/files/builders/tautulli/popular.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/builders/tautulli/popular.md",
        "tags": ["tautulli-builder", "collection-ordering"],
        "content": """collections:
  Most Popular Movies (30 Days):
    sync_mode: sync
    collection_order: custom
    tautulli_popular:
      list_days: 30
      list_size: 20
""",
    },
    {
        "name": "gold-multi-provider-heist",
        "kind": "official-gold",
        "source_path": "docs/files/builders/imdb/search.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/builders/imdb/search.md",
        "tags": ["tmdb-builder", "imdb-builder", "multi-builder-collection"],
        "content": """collections:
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
""",
    },
    {
        "name": "gold-radarr-tag-operations",
        "kind": "official-gold",
        "source_path": "docs/files/settings.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/settings.md",
        "tags": ["arr-operations"],
        "content": """collections:
  Radarr Backfill:
    build_collection: false
    radarr_taglist: backlog
    item_label: backlog
""",
    },
    {
        "name": "gold-default-imdb-call",
        "kind": "official-gold",
        "source_path": "docs/defaults/guide.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/defaults/guide.md",
        "tags": ["default-collection", "library-wiring"],
        "content": """libraries:
  TV Shows:
    collection_files:
      - default: imdb
        template_variables:
          use_popular: false
          use_lowest: false
          visible_library_top: true
          visible_home_top: true
          visible_shared_top: true
          collection_order: alpha
          schedule: weekly(wednesday)
""",
    },
    {
        "name": "gold-default-playlist-call",
        "kind": "official-gold",
        "source_path": "docs/defaults/playlist.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/defaults/playlist.md",
        "tags": ["default-playlist"],
        "content": """playlist_files:
  - default: playlist
    template_variables:
      libraries: Movies, TV Shows
      use_mcu: true
      use_xmen: false
      radarr_add_missing: true
""",
    },
    {
        "name": "gold-metadata-show-seasons",
        "kind": "official-gold",
        "source_path": "docs/files/metadata.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/metadata.md",
        "tags": ["metadata-match-edit", "metadata-show"],
        "content": """metadata:
  "Avatar: The Last Airbender":
    sort_title: Avatar 01
    seasons:
      1:
        title: "Book One: Water"
      3:
        episodes:
          21:
            summary: The Epic Series Final of Avatar The Last Airbender
""",
    },
    {
        "name": "gold-metadata-mapping-id",
        "kind": "official-gold",
        "source_path": "docs/files/metadata.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/metadata.md",
        "tags": ["metadata-match-edit", "metadata-mapping-id"],
        "content": """metadata:
  "Halo 4: Forward Unto Dawn":
    match:
      title:
        - Halo 4: Forward Unto Dawn
        - Halo 4 Forward Unto Dawn
    tmdb_show: 56295
    content_rating: R
""",
    },
    {
        "name": "gold-playlist-user-sync",
        "kind": "official-gold",
        "source_path": "docs/files/playlists.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/playlists.md",
        "tags": ["playlist-cross-library", "playlist-user-sync"],
        "content": """playlists:
  Marvel Cinematic Universe Chronological Order:
    sync_mode: sync
    libraries: Movies, TV Shows
    sync_to_users: all
    exclude_users:
      - kids
    trakt_list: https://trakt.tv/users/donxy/lists/marvel-cinematic-universe?sort=rank,asc
""",
    },
    {
        "name": "gold-dynamic-tmdb-people",
        "kind": "official-gold",
        "source_path": "docs/files/dynamic_types.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/dynamic_types.md",
        "tags": ["dynamic-collection", "dynamic-people"],
        "content": """dynamic_collections:
  TMDb Popular People:
    type: tmdb_popular_people
    data: 10
""",
    },
    {
        "name": "gold-dynamic-imdb-awards",
        "kind": "official-gold",
        "source_path": "docs/files/dynamic_types.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/dynamic_types.md",
        "tags": ["dynamic-collection", "dynamic-awards"],
        "content": """dynamic_collections:
  Oscar Awards Lists:
    type: imdb_awards
    data:
      event_id: ev0000003
      starting: latest-15
      ending: latest
""",
    },
    {
        "name": "gold-template-external-actor",
        "kind": "official-gold",
        "source_path": "docs/files/templates.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/templates.md",
        "tags": ["template-external", "tmdb-builder", "plex-search-builder"],
        "content": """external_templates:
  - file: config/my_templates.yml
collections:
  Bruce Lee:
    template:
      name: Actor
      person: 19429
""",
    },
    {
        "name": "gold-tvdb-arrowverse",
        "kind": "official-gold",
        "source_path": "docs/files/builders/tvdb/list.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/builders/tvdb/list.md",
        "tags": ["tvdb-builder", "collection-ordering"],
        "content": """collections:
  Arrowverse:
    tvdb_list_details: https://www.thetvdb.com/lists/arrowverse
    collection_order: custom
    sync_mode: sync
""",
    },
    {
        "name": "gold-mdblist-weekly-top",
        "kind": "official-gold",
        "source_path": "docs/files/builders/mdblist/list.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/builders/mdblist/list.md",
        "tags": ["mdblist-builder", "collection-ordering"],
        "content": """collections:
  Top Movies of The Week:
    mdblist_list:
      url: https://mdblist.com/lists/linaspurinis/top-watched-movies-of-the-week
      sort_by: imdbrating.desc
      limit: 10
    collection_order: custom
    sync_mode: sync
""",
    },
    {
        "name": "gold-mdblist-object-limit",
        "kind": "official-gold",
        "source_path": "docs/files/builders/mdblist/list.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/builders/mdblist/list.md",
        "tags": ["mdblist-builder", "collection-ordering"],
        "content": """collections:
  Serialized Crime Picks:
    mdblist_list:
      url: https://mdblist.com/lists/example/serialized-crime
      limit: 20
      sort_by: rank.asc
    collection_order: custom
    sync_mode: sync
""",
    },
    {
        "name": "gold-letterboxd-90s-endings",
        "kind": "official-gold",
        "source_path": "docs/files/builders/letterboxd/list.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/builders/letterboxd/list.md",
        "tags": ["letterboxd-builder", "collection-ordering"],
        "content": """collections:
  Vulture’s 101 Best Movie Endings From the 90s:
    letterboxd_list_details:
      url: https://letterboxd.com/brianformo/list/vultures-101-best-movie-endings/
      year: 1990-1999
    collection_order: custom
    sync_mode: sync
""",
    },
    {
        "name": "gold-letterboxd-note-filter",
        "kind": "official-gold",
        "source_path": "docs/files/builders/letterboxd/list.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/builders/letterboxd/list.md",
        "tags": ["letterboxd-builder", "collection-ordering"],
        "content": """collections:
  Four-Star Rewatches:
    letterboxd_list_details:
      url: https://letterboxd.com/example/list/rewatch-favorites/
      rating: 4-5
      note: rewatch
    collection_order: custom
    sync_mode: sync
""",
    },
    {
        "name": "gold-anilist-current-season",
        "kind": "official-gold",
        "source_path": "docs/files/builders/anilist/search.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/builders/anilist/search.md",
        "tags": ["anilist-builder", "anime-builder"],
        "content": """collections:
  Current Anime Season:
    anilist_search:
      season: current
      year:
      sort_by: popular
    collection_order: custom
    sync_mode: sync
""",
    },
    {
        "name": "gold-anilist-country-tag",
        "kind": "official-gold",
        "source_path": "docs/files/builders/anilist/search.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/builders/anilist/search.md",
        "tags": ["anilist-builder", "anime-builder"],
        "content": """collections:
  Japanese Pirate Anime:
    anilist_search:
      tag: Pirates
      country: JP
      sort_by: popular
    collection_order: custom
    sync_mode: sync
""",
    },
    {
        "name": "gold-anidb-tag-anime",
        "kind": "official-gold",
        "source_path": "docs/files/builders/anidb/overview.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/builders/anidb/overview.md",
        "tags": ["anidb-builder", "anime-builder"],
        "content": """collections:
  Pirates Anime:
    anidb_tag_name: Pirates
    collection_order: custom
    sync_mode: sync
""",
    },
    {
        "name": "gold-anidb-relation-franchise",
        "kind": "official-gold",
        "source_path": "docs/files/builders/anidb/relation.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/builders/anidb/relation.md",
        "tags": ["anidb-builder", "anime-builder"],
        "content": """collections:
  All Sword Art Online:
    anidb_relation: 8692
""",
    },
    {
        "name": "gold-mal-top-action",
        "kind": "official-gold",
        "source_path": "docs/files/builders/myanimelist/search.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/builders/myanimelist/search.md",
        "tags": ["mal-builder", "anime-builder"],
        "content": """collections:
  Top Action Anime:
    mal_search:
      limit: 100
      sort_by: score.desc
      genre: Action
    collection_order: custom
    sync_mode: sync
""",
    },
    {
        "name": "gold-mal-studio-score",
        "kind": "official-gold",
        "source_path": "docs/files/builders/myanimelist/search.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/builders/myanimelist/search.md",
        "tags": ["mal-builder", "anime-builder"],
        "content": """collections:
  Top Bones TV Anime:
    mal_search:
      type: tv
      studio: Bones
      score.gte: 7.5
      sort_by: score.desc
    collection_order: custom
    sync_mode: sync
""",
    },
    {
        "name": "gold-sonarr-tag-series",
        "kind": "official-gold",
        "source_path": "docs/files/builders/sonarr/taglist.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/builders/sonarr/taglist.md",
        "tags": ["sonarr-builder", "arr-operations"],
        "content": """collections:
  Sonarr Tag1 and Tag2 Series:
    sonarr_taglist: tag1, tag2
""",
    },
    {
        "name": "gold-boxofficemojo-worldwide",
        "kind": "official-gold",
        "source_path": "docs/files/builders/boxofficemojo/world.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/builders/boxofficemojo/world.md",
        "tags": ["boxofficemojo-builder", "collection-ordering"],
        "content": """collections:
  Worldwide Box Office This Year:
    mojo_world:
      year: current
    collection_order: custom
    sync_mode: sync
""",
    },
    {
        "name": "gold-template-conditional",
        "kind": "official-gold",
        "source_path": "docs/files/templates.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/templates.md",
        "tags": ["template-conditional"],
        "content": """templates:
  CustomTemplate:
    conditionals:
      offset:
        default: 15
        conditions:
          - align.exists: false
            value: 150
          - align: center
            value: 0
collections:
  Example:
    template:
      name: CustomTemplate
      align: center
""",
    },
    {
        "name": "gold-template-optional-null",
        "kind": "official-gold",
        "source_path": "docs/files/templates.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/templates.md",
        "tags": ["template-conditional", "template-optional"],
        "content": """templates:
  Actor:
    optional:
      - my_sync_mode
    sync_mode: <<my_sync_mode>>
collections:
  Chris Pratt:
    template:
      name: Actor
      my_sync_mode: null
""",
    },
    {
        "name": "gold-template-external-reuse",
        "kind": "official-gold",
        "source_path": "docs/files/templates.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/templates.md",
        "tags": ["template-external", "template-reuse"],
        "content": """external_templates:
  - file: config/templates/shared.yml
collections:
  Directors:
    template:
      name: PersonList
      role: director
""",
    },
    {
        "name": "gold-textfile-ranked-order",
        "kind": "official-gold",
        "source_path": "docs/files/builders/textfile/text-file.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/builders/textfile/text-file.md",
        "tags": ["textfile-builder", "collection-ordering"],
        "content": """collections:
  Hand Curated Watchlist:
    text_file: config/lists/watchlist.txt
    collection_order: custom
    sync_mode: sync
""",
    },
    {
        "name": "gold-textfile-episode-builder-level",
        "kind": "official-gold",
        "source_path": "docs/files/builders/textfile/text-file.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/builders/textfile/text-file.md",
        "tags": ["textfile-builder", "builder-level"],
        "content": """collections:
  Tracker Episodes:
    builder_level: episode
    text_file: config/lists/tracker-episodes.txt
    collection_order: custom
    sync_mode: sync
""",
    },
    {
        "name": "gold-smart-label-expanded",
        "kind": "official-gold",
        "source_path": "docs/files/settings.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/settings.md",
        "tags": ["smart-label", "trakt-builder"],
        "content": """collections:
  Marvel Cinematic Universe:
    trakt_list: https://trakt.tv/users/example/lists/mcu
    smart_label:
      sort_by: release.desc
      all:
        label: <<smart_label>>
""",
    },
    {
        "name": "gold-asset-first-overlay-config",
        "kind": "official-gold",
        "source_path": "docs/kometa/guides/assets.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/kometa/guides/assets.md",
        "tags": ["asset-workflow", "overlay-workflow", "library-operations"],
        "content": """libraries:
  Movies:
    overlay_files:
      - default: resolution
    operations:
      assets_for_all: true
settings:
  asset_directory: config/assets
  asset_folders: true
  prioritize_assets: true
""",
    },
    {
        "name": "gold-asset-directory-multi-root",
        "kind": "official-gold",
        "source_path": "docs/kometa/guides/assets.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/kometa/guides/assets.md",
        "tags": ["asset-workflow", "config-minimal"],
        "content": """settings:
  asset_directory:
    - config/assets
    - config/more_assets
  asset_folders: true
  asset_depth: 1
  create_asset_folders: true
  show_missing_assets: false
""",
    },
    {
        "name": "gold-library-operations-ratings",
        "kind": "official-gold",
        "source_path": "docs/config/operations.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/config/operations.md",
        "tags": ["library-operations", "ratings-workflow"],
        "content": """libraries:
  Movies:
    operations:
      plex_bulk_edit_batch_size: 500
      mass_audience_rating_update:
        - mdb
        - mdb_average
      mass_critic_rating_update:
        - imdb
        - omdb
""",
    },
    {
        "name": "gold-operations-blocks-scheduled",
        "kind": "official-gold",
        "source_path": "docs/config/operations.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/config/operations.md",
        "tags": ["library-operations", "scheduled-operations"],
        "content": """libraries:
  Movies:
    operations:
      - schedule: weekly(friday)
        mass_critic_rating_update:
          - tmdb
          - imdb
      - schedule: weekly(saturday)
        split_duplicates: true
""",
    },
    {
        "name": "gold-delete-unconfigured-managed-collections",
        "kind": "official-gold",
        "source_path": "docs/config/operations.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/config/operations.md",
        "tags": ["library-operations", "cleanup-workflow"],
        "content": """libraries:
  Movies:
    operations:
      delete_collections:
        configured: false
        managed: true
        less: 2
""",
    },
    {
        "name": "gold-content-rating-fallback-operation",
        "kind": "official-gold",
        "source_path": "docs/config/operations.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/config/operations.md",
        "tags": ["library-operations", "ratings-workflow"],
        "content": """libraries:
  Movies:
    operations:
      mass_content_rating_update:
        - mdb_commonsense
        - mdb_age_rating
        - NR
""",
    },
    {
        "name": "gold-original-title-anime-operation",
        "kind": "official-gold",
        "source_path": "docs/config/operations.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/config/operations.md",
        "tags": ["library-operations", "anime-workflow"],
        "content": """libraries:
  Anime:
    operations:
      mass_original_title_update:
        - anidb_official
        - mal
""",
    },
    {
        "name": "gold-mass-poster-textless",
        "kind": "official-gold",
        "source_path": "docs/config/operations.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/config/operations.md",
        "tags": ["library-operations", "poster-workflow"],
        "content": """libraries:
  Movies:
    operations:
      mass_poster_update:
        source: tmdb
        language: xx
        ignore_overlays: true
""",
    },
    {
        "name": "gold-metadata-backup-operation",
        "kind": "official-gold",
        "source_path": "docs/config/operations.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/config/operations.md",
        "tags": ["library-operations", "metadata-backup"],
        "content": """libraries:
  Movies:
    operations:
      metadata_backup:
        path: config/backups/movies.yml
        sync_tags: true
        add_blank_entries: false
""",
    },
    {
        "name": "gold-reporting-config",
        "kind": "official-gold",
        "source_path": "docs/config/libraries.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/config/libraries.md",
        "tags": ["reporting", "config-minimal"],
        "content": """libraries:
  Movies:
    report_path: config/reports/movies.yml
settings:
  save_report: true
  show_missing: true
  show_filtered: false
  show_unfiltered: false
""",
    },
    {
        "name": "gold-reporting-missing-pipeline",
        "kind": "official-gold",
        "source_path": "docs/config/libraries.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/config/libraries.md",
        "tags": ["reporting", "config-minimal"],
        "content": """libraries:
  Movies:
    report_path: config/reports/movies.yml
settings:
  save_report: true
  show_missing: true
  only_filter_missing: true
  missing_only_released: true
  show_filtered: false
""",
    },
    {
        "name": "gold-collection-report-controls",
        "kind": "official-gold",
        "source_path": "docs/files/settings.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/settings.md",
        "tags": ["reporting", "collection-settings"],
        "content": """collections:
  Missing Recent Sci-Fi:
    trakt_list: https://trakt.tv/users/example/lists/sci-fi
    missing_only_released: true
    only_filter_missing: true
    show_missing: true
    show_filtered: true
    save_report: true
""",
    },
    {
        "name": "gold-remove-overlay-label-season",
        "kind": "official-gold",
        "source_path": "docs/kometa/guides/overlays.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/kometa/guides/overlays.md",
        "tags": ["overlay-workflow", "collection-settings"],
        "content": """collections:
  Remove Overlay Labels:
    build_collection: false
    builder_level: season
    item_label.remove: Overlay
    plex_search:
      all:
        season_label: Overlay
        title: NAME OF SHOW HERE
""",
    },
    {
        "name": "gold-remove-overlay-label-episode",
        "kind": "official-gold",
        "source_path": "docs/kometa/guides/overlays.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/kometa/guides/overlays.md",
        "tags": ["overlay-workflow", "collection-settings"],
        "content": """collections:
  Remove Overlay Labels:
    build_collection: false
    builder_level: episode
    item_label.remove: Overlay
    plex_search:
      all:
        episode_label: Overlay
        title: The Expanse
""",
    },
    {
        "name": "gold-collection-name-mapping-assets",
        "kind": "official-gold",
        "source_path": "docs/kometa/guides/assets.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/kometa/guides/assets.md",
        "tags": ["asset-workflow", "collection-settings"],
        "content": """collections:
  /// < : ** : > ?:
    name_mapping: crazy-punctuation-collection
    trakt_list: https://trakt.tv/users/moonilism/lists/a24
""",
    },
    {
        "name": "gold-server-preroll-schedule",
        "kind": "official-gold",
        "source_path": "docs/files/settings.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/settings.md",
        "tags": ["collection-settings", "server-preroll"],
        "content": """collections:
  December Preroll:
    build_collection: false
    server_preroll: "\\\\path\\\\to\\\\holiday-preroll.mp4"
    schedule: range(12/01-12/31)
""",
    },
    {
        "name": "gold-sync-to-trakt-list",
        "kind": "official-gold",
        "source_path": "docs/files/settings.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/settings.md",
        "tags": ["collection-settings", "trakt-builder"],
        "content": """collections:
  Weekly Top 10:
    trakt_chart: trending
    limit: 10
    sync_mode: sync
    sync_to_trakt_list: weekly-top-10
    sync_missing_to_trakt_list: true
""",
    },
    {
        "name": "gold-item-language-preferences",
        "kind": "official-gold",
        "source_path": "docs/files/item_updates.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/item_updates.md",
        "tags": ["item-updates", "language-preferences"],
        "content": """collections:
  German Audio Favorites:
    plex_search:
      all:
        genre: Drama
    item_metadata_language: de-DE
    item_audio_language: de-DE
    item_subtitle_language: en-US
    item_use_original_title: yes
""",
    },
    {
        "name": "gold-item-episode-retention",
        "kind": "official-gold",
        "source_path": "docs/files/item_updates.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/item_updates.md",
        "tags": ["item-updates", "show-policies"],
        "content": """collections:
  Daily Shows:
    plex_search:
      all:
        genre: Talk Show
    item_keep_episodes: 5_latest
    item_delete_episodes: week
    item_episode_sorting: newest
""",
    },
    {
        "name": "gold-item-arr-tag-sync",
        "kind": "official-gold",
        "source_path": "docs/files/arr.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/arr.md",
        "tags": ["arr-operations", "item-updates"],
        "content": """collections:
  UHD Backlog:
    radarr_taglist: backlog
    build_collection: false
    item_radarr_tag.sync:
      - uhd
      - backlog
""",
    },
    {
        "name": "gold-playlist-summary-poster",
        "kind": "official-gold",
        "source_path": "docs/files/updates.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/updates.md",
        "tags": ["playlist-cross-library", "playlist-updates"],
        "content": """playlists:
  Sci-Fi Night:
    libraries: Movies, TV Shows
    trakt_list: https://trakt.tv/users/example/lists/sci-fi-night
    summary: Prime-time science fiction picks across shared libraries
    url_poster: https://example.com/scifi-night.jpg
""",
    },
    {
        "name": "gold-dynamic-audio-languages",
        "kind": "official-gold",
        "source_path": "docs/files/dynamic_types.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/dynamic_types.md",
        "tags": ["dynamic-collection", "dynamic-language"],
        "content": """dynamic_collections:
  Audio Languages:
    type: audio_language
    title_format: Top <<key_name>> Movies
""",
    },
    {
        "name": "gold-dynamic-editions",
        "kind": "official-gold",
        "source_path": "docs/files/dynamic_types.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/dynamic_types.md",
        "tags": ["dynamic-collection", "dynamic-edition"],
        "content": """dynamic_collections:
  Editions:
    type: edition
    title_format: <<key_name>> Cuts
""",
    },
    {
        "name": "gold-metadata-edition-match",
        "kind": "official-gold",
        "source_path": "docs/files/metadata.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/metadata.md",
        "tags": ["metadata-match-edit", "metadata-edition"],
        "content": """metadata:
  Star Wars 4K77:
    match:
      title: Star Wars
      edition_contains: 4K77
    summary: Fan preservation edition metadata
""",
    },
    {
        "name": "gold-metadata-show-language",
        "kind": "official-gold",
        "source_path": "docs/files/metadata.md",
        "source_url": "https://github.com/Kometa-Team/Kometa/blob/master/docs/files/metadata.md",
        "tags": ["metadata-match-edit", "metadata-show"],
        "content": """metadata:
  Dark:
    metadata_language: de-DE
    use_original_title: yes
    seasons:
      1:
        audio_language: de-DE
        subtitle_language: en-US
""",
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


def write_gold_examples() -> list[dict]:
    created = []
    ensure_dir(GOLD_EXAMPLES_ROOT)
    for spec in GOLD_SNIPPETS:
        dest = GOLD_EXAMPLES_ROOT / f"{spec['name']}.yml"
        write_text(dest, spec["content"])
        record = {
            "kind": spec["kind"],
            "name": spec["name"],
            "source_path": spec["source_path"],
            "source_url": spec["source_url"],
            "tags": spec["tags"],
        }
        if "author" in spec:
            record["author"] = spec["author"]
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
    clear_existing_outputs(GOLD_EXAMPLES_ROOT)
    official = write_official_examples()
    community = write_manual_curations()
    gold = write_gold_examples()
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
        "gold_examples": len(gold),
        "gold_topics": sorted({tag for entry in gold for tag in entry["tags"]}),
    }
    write_json(COMMUNITY_CURATED_ROOT / "manifest.json", manifest)
    write_json(
        GOLD_EXAMPLES_ROOT / "manifest.json",
        {
            "gold_examples": len(gold),
            "gold_authors": sorted({entry.get("author", "Kometa-Team") for entry in gold}),
            "gold_topics": sorted({tag for entry in gold for tag in entry["tags"]}),
        },
    )
    print(
        f"Created {len(official)} official examples, {len(community)} community curated examples, and {len(gold)} gold snippets"
    )


if __name__ == "__main__":
    main()

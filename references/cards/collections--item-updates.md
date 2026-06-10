# Collection Item Updates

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

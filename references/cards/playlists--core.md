# Playlist Core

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

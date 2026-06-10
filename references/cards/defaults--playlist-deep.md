# Default Playlist Deep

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

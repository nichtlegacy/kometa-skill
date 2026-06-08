---
name: kometa-playlists
description: Use whenever the user wants a Kometa playlist file, cross-library playlist YAML, sync-to-user behavior, playlist review, or help understanding where `playlist_files` belongs versus where `playlists:` belongs. Use this skill for any request that should produce a standalone playlist definition.
metadata:
  short-description: Build and review Kometa playlist files
---

# Kometa Playlists

Own standalone playlist files.

## Goal

- Produce valid-looking `playlists:` files.
- Keep playlist definitions separate from `config.yml`.
- Call out the single-builder constraint.

## Output contract

Return:

1. YAML for a playlist file
2. 2-5 short bullets on libraries, sync behavior, and builder choice
3. Caveats for root-level `playlist_files` wiring in `config.yml`

## Belongs here

- `playlists:`
- `libraries`
- `sync_to_users`
- `exclude_users`
- `delete_playlist`
- one playlist builder per playlist entry

## Does not belong here

- `playlist_files:` from `config.yml`
- multiple builders combined in one playlist
- collection-only guidance about `collections:`

## Rules

- Playlist files are referenced at root `playlist_files` in `config.yml`.
- Playlists use one builder each because order is inherited from that builder.
- If the user wants multiple source lists combined, explain that this belongs in collections, not playlists, unless they are willing to choose a single builder source.

## Example playlist

```yaml
playlists:
  Marvel Cinematic Universe Chronological Order:
    sync_mode: sync
    libraries: Movies, TV Shows
    sync_to_users: User1, someone@somewhere.com, User3
    trakt_list: https://trakt.tv/users/donxy/lists/marvel-cinematic-universe
    summary: Marvel Cinematic Universe In Chronological Order
```

## Good local references

- `references/cards/files--playlists.md`
- `references/cards/config--playlists.md`
- `examples/community/full/BSM-Elf/config_with_full_overlays.yml` for root `playlist_files` wiring context

## Review checklist

- Is the user looking for a playlist file or just the `playlist_files` reference in `config.yml`?
- Is `playlists:` the top-level key?
- Is there exactly one builder per playlist entry?
- Are the libraries named and plausible?

## Stopping condition

Finish when the playlist file is valid-looking and the user knows it must be referenced from root `playlist_files` in `config.yml`.

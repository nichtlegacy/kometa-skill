# Logs Reading

- Canon: `docs/kometa/logs.md`, `docs/kometa/guides/overlays.md`

## Read In This Order

- version header near the top
- `[CRITICAL]` lines
- `[ERROR]` lines
- relevant item lines immediately above the error

## Common Pattern Mapping

- `trakt_list requires Trakt to be configured`
  - missing connector in `config.yml`
- `Playlist Error: Library: XYZ not defined`
  - wrong Plex library name or missing library reference
- `Overlay Error: This item's poster already has an Overlay`
  - Plex returned already-overlaid art; manual clean art or asset workflow fix needed
- `cannot identify image file ... Original Posters`
  - clean-art backup is corrupt or unreadable
- `Overlay Update Not Needed`
  - success path, not an error

## Review Output

- classify whether the failure is wrong file type, wrong nesting, missing dependency, or unsafe workflow
- when the log points to config, give the smallest config snippet that would fix it

# Anime Collections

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

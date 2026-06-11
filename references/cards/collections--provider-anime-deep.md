# Anime Provider Deep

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

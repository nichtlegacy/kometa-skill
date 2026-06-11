# Using This Library In Codex Or Claude

## Fast path

When the task is ambiguous, start with the router skill.

Good prompt:

```text
Use kometa-router.
I want a Kometa config for Movies and TV with overlays and one shared playlist.
```

The router should name the target file type first, then hand off to the smallest correct skill.

## Direct skill usage

Use the domain skill directly when the file type is already obvious.

- `kometa-config-core`
  - for `config.yml`
- `kometa-defaults`
  - for `default:` calls and `template_variables`
- `kometa-custom-overlays`
  - for standalone `overlays:` files
- `kometa-custom-collections`
  - for standalone `collections:` files
- `kometa-metadata-files`
  - for standalone `metadata:` files
- `kometa-playlists`
  - for standalone `playlists:` files
- `kometa-dynamic-collections`
  - for `dynamic_collections:` work
- `kometa-debug-review`
  - for broken YAML, wrong nesting, and wrong file-type placement

## Best grounding order

For higher-quality answers, feed the model context in this order:

1. Relevant `references/cards/*`
2. One or two `examples/gold/*` snippets
3. If needed, one `examples/community/curated/*` example
4. Only then a larger `examples/community/full/*` source

Do not start with huge community configs unless the task is specifically about reduction or review.

## Good prompt patterns

### Generate a config

```text
Use kometa-config-core.
Target file type: config.yml.
Build a minimal config for a Movies library with Plex and TMDb.
Keep secrets as placeholders.
Use the gold config snippet as the style floor, not the ceiling.
```

### Generate an overlay

```text
Use kometa-custom-overlays.
Target file type: overlay file.
Create a text overlay that places the release year in the top-left corner.
Keep it smaller than the community example if possible.
```

### Generate a deep collection

```text
Use kometa-custom-collections.
Target file type: collection file.
Build a TMDb discover collection for high rated sci-fi movies.
Use one collections card and one gold snippet first.
Explain collection_order, sync_mode, and any provider dependency.
```

### Generate a defaults pack safely

```text
Use kometa-defaults.
Target file type: config.yml file-reference block.
Build a default overlay or collection pack call only.
Use per-key template_variables where supported.
Do not switch to raw overlays: or collections: unless the default cannot express the request.
```

### Generate a text file collection

```text
Use kometa-custom-collections.
Target file type: collection file.
Build a text_file collection from config/lists/watchlist.txt.
Keep exact file order and call out if builder_level is needed.
```

### Generate reusable templates

```text
Use kometa-custom-collections.
Target file type: collection file.
Import external_templates from one shared file and keep the template call minimal.
Explain any default/optional/conditional variable behavior you rely on.
```

### Generate a collection that edits items

```text
Use kometa-custom-collections.
Target file type: collection file.
Build a selector plus item updates for labels, languages, or show-retention policies.
Explain why this belongs in a collection file and not a metadata file.
```

### Generate metadata safely

```text
Use kometa-metadata-files.
Target file type: metadata file.
Edit Avatar: The Last Airbender season titles and one episode summary.
Prefer mapping_id or explicit title/year matching when ambiguity exists.
```

### Generate a playlist with artwork

```text
Use kometa-playlists.
Target file type: playlist file.
Create one builder-based playlist with a custom summary and poster URL.
Keep the one-builder rule explicit.
```

### Generate dynamic collections

```text
Use kometa-dynamic-collections.
Target file type: collection file.
Create dynamic Oscar winner collections by year.
Explain the type, required data block, and naming behavior.
```

### Generate asset-first overlay wiring

```text
Use kometa-config-core.
Target file type: config.yml.
Build the smallest asset-first overlay workflow for Movies.
Use asset_directory, prioritize_assets, and the needed library operations.
Call out any image-bloat traps.
```

### Review logs

```text
Use kometa-debug-review.
Read this Kometa log excerpt.
Classify the problem as wrong file type, wrong nesting, missing dependency, or unsafe assumption.
If config is the fix, show the smallest relevant YAML only.
```

### Review broken YAML

```text
Use kometa-debug-review.
Review this snippet.
Use the required review sections exactly.
Tell me whether this belongs in config.yml, a collection file, an overlay file, a metadata file, or a playlist file.
```

## Output expectations

For generation tasks, the model should return:

1. The YAML
2. A short rationale
3. Caveats and missing dependencies

For review tasks, the model should return:

1. `Target file type`
2. `valid`
3. `wrong file type`
4. `wrong nesting`
5. `missing dependency`
6. `unsafe assumption`
7. `fixed YAML`

## Example sets

- `examples/gold/`
  - smallest teaching snippets
  - includes deeper collection snippets for TMDb, Trakt, IMDb, Plex, Tautulli, multi-builder, and operations-only flows
  - also includes defaults, metadata hierarchy, playlist sync, playlist artwork, dynamic types, template grounding, asset-first overlay wiring, library operations, report-control snippets, and item-update examples
- `examples/community/curated/`
  - compact real-world examples
- `examples/community/full/`
  - large real-world corpus for deeper study
- `examples/broken/`
  - negative fixtures for review and repair

## Practical rule

If the model starts inventing large Kometa files from scratch, stop and give it one card plus one gold snippet first.

For operations, assets, reports, and logs, the best pair is usually one of:

- `references/cards/config--operations.md` + `examples/gold/gold-library-operations-ratings.yml`
- `references/cards/config--operations.md` + `examples/gold/gold-operations-blocks-scheduled.yml`
- `references/cards/config--operations.md` + `examples/gold/gold-delete-unconfigured-managed-collections.yml`
- `references/cards/config--asset-workflow.md` + `examples/gold/gold-asset-directory-multi-root.yml`
- `references/cards/overlays--clean-art.md` + `examples/gold/gold-asset-first-overlay-config.yml`
- `references/cards/overlays--clean-art.md` + `examples/gold/gold-remove-overlay-label-episode.yml`
- `references/cards/config--reports.md` + `examples/gold/gold-reporting-config.yml`
- `references/cards/config--reports.md` + `examples/gold/gold-reporting-missing-pipeline.yml`
- `references/cards/logs--reading.md` + one file from `evals/fixtures/*.log`

For defaults, templates, text-file lists, and smart labels, strong pairs are:

- `references/cards/defaults--overlay-packs.md` + `examples/gold/gold-default-ribbon-priority-call.yml`
- `references/cards/defaults--collection-packs.md` + `examples/gold/gold-default-seasonal-data-call.yml`
- `references/cards/builders--textfile.md` + `examples/gold/gold-textfile-ranked-order.yml`
- `references/cards/templates--conditionals.md` + `examples/gold/gold-template-conditional.yml`
- `references/cards/collections--smart-label.md` + `examples/gold/gold-smart-label-expanded.yml`

For deeper defaults pack work, strong pairs are:

- `references/cards/defaults--ratings-pack.md` + `examples/gold/gold-default-ratings-episode-call.yml`
- `references/cards/defaults--streaming-pack.md` + `examples/gold/gold-default-streaming-originals-call.yml`
- `references/cards/defaults--resolution-pack.md` + `examples/gold/gold-default-resolution-4k-library-call.yml`
- `references/cards/defaults--languages-pack.md` + `examples/gold/gold-default-languages-subtitles-call.yml`
- `references/cards/defaults--network-pack.md` + `examples/gold/gold-default-network-episode-white-call.yml`
- `references/cards/defaults--studio-pack.md` + `examples/gold/gold-default-studio-bigger-season-call.yml`

For deeper provider-matrix work, strong pairs are:

- `references/cards/collections--provider-tmdb-deep.md` + `examples/gold/gold-tmdb-watch-provider-region.yml`
- `references/cards/collections--provider-imdb-deep.md` + `examples/gold/gold-imdb-language-keyword.yml`
- `references/cards/collections--provider-trakt-deep.md` + `examples/gold/gold-trakt-chart-time-window.yml`
- `references/cards/collections--provider-mdblist-deep.md` + `examples/gold/gold-mdblist-object-limit.yml`
- `references/cards/collections--provider-letterboxd-deep.md` + `examples/gold/gold-letterboxd-note-filter.yml`
- `references/cards/collections--provider-anime-deep.md` + `examples/gold/gold-anilist-country-tag.yml`

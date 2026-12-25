# Architecture

```
Kaggle dataset ─► metadata.py ─► site/public/*.json ─► links.py ─► links.json ─► Vue site ─► GitHub Pages
                      ▲                                    ▲
     curated/ names and notes,                         Wikipedia
     cached Nominatim lookups
```

| Stage | Command | What it does |
|---|---|---|
| Download | `make data` | Fetches the World Athletics results from Kaggle |
| Aggregate | `make metadata` | Resolves names to cities, then writes best times, latest times, record history and coverage |
| Link | `make links` | Finds a Wikipedia page for athletes not already in `links.json`; those without one are remembered in `cache/` and rechecked about every 30 days |
| Build | `make build` | Builds the static site |

The `refresh-data` workflow runs these daily, commits changed JSON and deploys.

## Decisions

- **Cities are resolved before grouping.** `curated/city-aliases.csv` maps venues and duplicate spellings to one city, so a record can't be split between two names. Unreviewed names that look like venues are printed for review.
- **Generated JSON and the lookup caches are committed**, so a daily run only looks up what is new.
- **History loads on demand.** It is the largest file and is needed only when a city is opened.
- **The refresh date moves only when data changes**, so quiet days produce no commit.

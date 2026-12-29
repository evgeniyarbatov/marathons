# marathons

## What it does

Static site rendering world marathon records (from a Kaggle dataset scraped
from World Athletics), with Wikipedia links to each athlete. Deployed to
https://evgeniyarbatov.github.io/marathons/ via GitHub Pages.

## Key files / entry points

- `Makefile` — pipeline steps: `data` -> `metadata` -> `links` -> `build`.
- `scripts/metadata.py` — builds `site/public/{marathons,best_times,latest_times,history,coverage}.json` from the raw CSV; the site loads `history.json` only when a city is opened.
- `scripts/cities.py` — maps raw names to cities using `curated/city-aliases.csv` and reports new names that look like venues.
- `curated/result-notes.csv` — sourced notes shown beside a single result (matched on name, city and date).
- `scripts/links.py` — builds `site/public/links.json` (Wikipedia lookups per athlete).
- `site/` — Vue 3 + Vite frontend, with a static header and JSON-LD in `site/index.html` and a `site/sitemap.xml` template, all filled from `coverage.json` by `site/vite.config.js`.
- `.github/workflows/refresh-data.yml` — daily Kaggle pull; commits changed JSON and calls `deploy.yml`.
- `.github/workflows/deploy.yml` — builds `site/` and publishes to GitHub Pages.
- `.github/workflows/ci.yml` — tests, pre-commit and site build on PRs and main.
- `cache/` — committed lookup caches: Nominatim geocoding, and athletes without a Wikipedia page (written by `links.py`).

## How to run

```bash
make setup      # uv sync deps
make data       # download and unzip Kaggle dataset -> data/
make metadata   # regenerate the JSON files consumed by the site
make review-names  # race names that look like venues; /review-names proposes aliases
make links      # regenerate links.json
make run        # site dev server (npm run dev)
make build      # build site into site/dist
```

## Conventions / gotchas

- Python deps via `uv` (`uv sync`, `uv run`); Node deps in `site/` via `npm`.
- `make data` requires `KAGGLE_API_TOKEN` (repo secret in CI) or `kaggle auth login` locally.
- Site is served under `/marathons/` (Vite `base`); fetch public files via `import.meta.env.BASE_URL`, not `/`.
- `site/public/*.json` and `cache/` are committed on purpose: `links.py` and geocoding only look up entries missing from them. `links.py` also rechecks each athlete without a page about once every 30 days.
- `github-actions[bot]` commits data to `main` daily; pull before pushing.
- In `curated/city-aliases.csv`, set `year` when a venue name exists in several cities (`Olympic Stadium`); a row mapping a name to itself marks it as reviewed or fixes its country.
- `coverage.json`'s `Refreshed` date moves only when other data changes, so quiet days produce no commit.
- Nominatim allows 1 request/second; geocoding failures must raise, never be cached as `None`.
- Tests: `make test` (unittest, `tests/`; fails if coverage drops); pre-commit runs mypy strict on `tests/` too.

## Design principles

- **Show the rule and the source.** The site states the inclusion times, where results come from and when they were refreshed.
- **Correct names in reviewed files**, not in code: `curated/` holds every manual decision.
- **Refresh unattended.** Runs are repeatable, and a day without new results produces no commit.

## Before you finish a change

- Search for functions, files, settings and dependencies the change left unused, and delete them. Don't comment code out.
- In the same commit, correct whatever the change made wrong in `README.md`, `docs/` and this file. Fix stale lines you come across.
- If the project's purpose or audience changed, rewrite the opening of `README.md` and this file, and propose a new GitHub description.
- Run the tests. The `upkeep` workflow also fails on broken doc links, documented `make` targets that don't exist, and unused Python code.

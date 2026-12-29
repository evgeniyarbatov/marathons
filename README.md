# Marathons

Best and latest winning times for marathons worldwide, how each city's record fell, and Wikipedia links to athletes.

Covers results listed by World Athletics: 2:12:00 or faster for men, 2:30:00 or faster for women.

**Site:** https://evgeniyarbatov.github.io/marathons/

![Sortable table of the fastest and latest winners in each marathon city](docs/screenshot.png)

## How it works

1. [Kaggle dataset](https://www.kaggle.com/datasets/evgenyarbatov/marathon-running-times) of World Athletics marathon results.
2. `scripts/metadata.py` aggregates per-city stats, best and latest times and record history. Venues and duplicate spellings are merged using `curated/city-aliases.csv`; other cities are geocoded via Nominatim.
3. `scripts/links.py` looks up each athlete on Wikipedia.
4. The Vue + Vite site in `site/` renders the resulting JSON.

The `refresh-data` GitHub Actions workflow runs this daily, commits any changed data and deploys to GitHub Pages.

## How to run

```bash
make setup      # uv sync deps
make data       # download Kaggle dataset (needs KAGGLE_API_TOKEN or `kaggle auth login`)
make metadata   # build the JSON files the site reads
make links      # build links.json
make test       # unit tests and coverage
make run        # site dev server
make build      # build site into site/dist
```

Pipeline and design decisions: [docs/architecture.md](docs/architecture.md).

## License

[MIT](LICENSE.md)

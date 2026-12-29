---
name: review-names
description: Identify race names that look like venues instead of cities, and propose sourced rows for curated/city-aliases.csv. Use when the refresh warns "Looks like a venue" or someone reports a race under the wrong city.
---

1. Run `git pull`, then `make data` and `make review-names`. It prints each unknown name with its dates, fastest runners and the geocoder's guess. If there are none, say so and stop.
2. Identify the race from the date and runner, not from the name alone. Search the web when you aren't certain. The city is where the race was held.
3. Write one `name,year,city,country,reason` row per name, matching the existing rows:
   - Spell the city as the file and `site/public/marathons.json` already do (`Moskva`, not `Moscow`).
   - Set `year` when the venue name exists in more than one city. Otherwise leave it empty.
   - For a real city, map the name to itself with the reason `reviewed: is a city`.
4. Show the rows with a source for each, and list names you couldn't settle. Ask before editing `curated/`.
5. Once confirmed, add the rows in alphabetical order. Run `make metadata`, `make review-names` and `make test`. Check `git diff --stat`: only `curated/`, `cache/` and `site/public/` should change.
6. Commit only when asked. A push to `main` deploys the site.

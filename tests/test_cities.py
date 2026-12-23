import json
import os
import sys
import unittest
from collections import defaultdict
from pathlib import Path

import pandas as pd

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts")
)

from cities import Alias, load_aliases, needs_review, resolve_cities, search_names

ROOT = Path(__file__).resolve().parents[1]

ALIASES = [
    Alias("Florence", None, "Firenze", "it"),
    Alias("Olympic Stadium", 2012, "London", "gb"),
]


def races(*rows: tuple[str, int]) -> pd.DataFrame:
    return pd.DataFrame(rows, columns=["City", "Year"])


class ResolveCitiesTests(unittest.TestCase):
    def test_merges_spellings_and_places_venues_by_year(self) -> None:
        df = resolve_cities(
            races(("Florence", 2026), ("Firenze", 2025), ("Olympic Stadium", 2012)), ALIASES
        )
        self.assertEqual(df["City"].tolist(), ["Firenze", "Firenze", "London"])


class NeedsReviewTests(unittest.TestCase):
    def review(self, *rows: tuple[str, int], addresstype: str = "city") -> list[str]:
        df = resolve_cities(races(*rows), ALIASES)
        return needs_review(df, ALIASES, lambda _: {"addresstype": addresstype})

    def test_reports_new_venues_but_not_cities(self) -> None:
        self.assertEqual(
            self.review(("Oslo", 2026), ("Bislett Stadion", 2026)), ["Bislett Stadion"]
        )
        self.assertEqual(self.review(("Letná", 2026), addresstype="park"), ["Letná"])

    def test_reports_known_venue_in_an_unreviewed_year(self) -> None:
        self.assertEqual(
            self.review(("Olympic Stadium", 2012), ("Olympic Stadium", 2030)),
            ["Olympic Stadium (2030)"],
        )


class SearchNamesTests(unittest.TestCase):
    def test_includes_source_spelling_and_english_name(self) -> None:
        df = resolve_cities(races(("Florence", 2026), ("München", 2026)), ALIASES)
        munich = {"name": "Munich", "address": {"country_code": "de"}}
        names = search_names(df, {"Firenze": "it"}, lambda _: munich)
        self.assertEqual(names, {"Firenze": ["Florence"], "München": ["Munich"]})


class PublishedDataTests(unittest.TestCase):
    def setUp(self) -> None:
        self.aliases = load_aliases(str(ROOT / "curated" / "city-aliases.csv"))
        self.cities = json.loads((ROOT / "site/public/marathons.json").read_text())

    def test_no_aliased_name_is_published_as_a_city(self) -> None:
        targets = {a.city for a in self.aliases}
        aliased = {a.name for a in self.aliases} - targets
        self.assertEqual(aliased & {c["City"] for c in self.cities}, set())

    def test_every_city_has_one_country(self) -> None:
        countries = defaultdict(set)
        for alias in self.aliases:
            countries[alias.city].add(alias.country)
        self.assertEqual([c for c, found in countries.items() if len(found) > 1], [])
        self.assertEqual([c["City"] for c in self.cities if not c["Country"]], [])


if __name__ == "__main__":
    unittest.main()

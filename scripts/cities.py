import csv
import os
import re
from collections.abc import Callable
from typing import Any, NamedTuple

import pandas as pd

ALIASES_FILE = "curated/city-aliases.csv"

VENUE_WORDS = re.compile(
    r"stadi|estadi|estádi|stade\b|arena|coliseum|park\b|hall\b|cent(er|re)\b|square|platz|markt"
    r"|ground\b|complex|monument|\btere?\b|palace|bridge|airport|circuit| to | - ",
    re.IGNORECASE,
)
SETTLEMENT_TYPES = {
    "administrative",
    "census",
    "city",
    "country",
    "county",
    "municipality",
    "province",
    "region",
    "state",
    "state_district",
    "suburb",
    "town",
    "village",
}


class Alias(NamedTuple):
    name: str
    year: int | None
    city: str
    country: str


def load_aliases(path: str = ALIASES_FILE) -> list[Alias]:
    with open(path, encoding="utf-8", newline="") as f:
        return [
            Alias(
                row["name"],
                int(row["year"]) if row["year"] else None,
                row["city"],
                row["country"],
            )
            for row in csv.DictReader(f)
        ]


def resolve_cities(df: pd.DataFrame, aliases: list[Alias]) -> pd.DataFrame:
    """Replace City with the reviewed city, keeping the source's spelling in Raw City."""
    by_key = {(a.name, a.year): a.city for a in aliases}

    def resolve(name: str, year: int) -> str:
        return by_key.get((name, year)) or by_key.get((name, None)) or name

    df = df.copy()
    df["Raw City"] = df["City"]
    df["City"] = [resolve(name, year) for name, year in zip(df["City"], df["Year"], strict=True)]
    return df


def reviewed_countries(aliases: list[Alias]) -> dict[str, str]:
    return {a.city: a.country for a in aliases}


def needs_review(
    df: pd.DataFrame,
    aliases: list[Alias],
    locate: Callable[[str], dict[str, Any] | None],
) -> list[str]:
    """Raw names no alias covers that look like a venue rather than a city."""
    reviewed = {(a.name, a.year) for a in aliases}
    year_specific = {a.name for a in aliases if a.year is not None}
    targets = {a.city for a in aliases}
    found = []
    for name, year in sorted(set(zip(df["Raw City"], df["Year"], strict=True))):
        if (name, None) in reviewed or (name, year) in reviewed:
            continue
        if name in year_specific and name not in targets:
            found.append(f"{name} ({year})")
            continue
        location = locate(name)
        if (
            VENUE_WORDS.search(name)
            or location is None
            or location.get("addresstype") not in SETTLEMENT_TYPES
        ):
            found.append(name)
    return list(dict.fromkeys(found))


def print_review(names: list[str]) -> None:
    prefix = "::warning::" if os.environ.get("GITHUB_ACTIONS") else ""
    for name in names:
        print(f"{prefix}Looks like a venue, add it to {ALIASES_FILE}: {name}")


def search_names(
    df: pd.DataFrame,
    reviewed: dict[str, str],
    locate: Callable[[str], dict[str, Any] | None],
) -> dict[str, list[str]]:
    """Other spellings per city, so that searching Munich finds München."""
    names: dict[str, list[str]] = {}
    for city, raw in df.groupby("City")["Raw City"]:
        others = set(raw)
        location = locate(str(city))
        # The geocoder can land in another country, where its name is for the wrong place.
        if location and location["address"].get("country_code") == reviewed.get(
            str(city), location["address"].get("country_code")
        ):
            others.add(location["name"])
        names[str(city)] = sorted(others - {city})
    return names

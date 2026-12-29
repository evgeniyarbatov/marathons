import sys
from collections.abc import Callable
from typing import Any

import pandas as pd
from cities import load_aliases, needs_review, resolve_cities
from metadata import load_results
from utils import call_nominatim_api

MAX_LISTED = 20


def describe(
    df: pd.DataFrame, name: str, locate: Callable[[str], dict[str, Any] | None]
) -> list[str]:
    """What is needed to identify the race behind a name from needs_review."""
    # A venue that moves between cities is reported with its year.
    matches = [
        name in (raw, f"{raw} ({year})")
        for raw, year in zip(df["Raw City"], df["Year"], strict=True)
    ]
    races = df[matches]
    fastest = races.sort_values("Time").drop_duplicates("Date").sort_values("Date")
    lines = [f"{name}: {len(races)} results on {len(fastest)} dates"]
    lines += [
        f"  {row['Date']:%Y-%m-%d} {row['Name']} {row['Time']}"
        for _, row in fastest.tail(3).iterrows()
    ]
    location = locate(str(races["Raw City"].iloc[0]))
    place = f"{location['addresstype']}, {location['display_name']}" if location else "nothing"
    return [*lines, f"  geocoder: {place}"]


def main(marathon_data: str) -> None:
    aliases = load_aliases()
    df = resolve_cities(load_results(marathon_data), aliases)
    names = needs_review(df, aliases, call_nominatim_api)
    print(f"{len(names)} names to review")
    for name in names[:MAX_LISTED]:
        print("\n".join(describe(df, name, call_nominatim_api)))
    if len(names) > MAX_LISTED:
        print(f"... {len(names) - MAX_LISTED} more")


if __name__ == "__main__":
    main(*sys.argv[1:])

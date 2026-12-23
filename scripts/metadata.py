import csv
import json
import os
import sys
from datetime import UTC, datetime
from typing import Any

import pandas as pd
from cities import (
    load_aliases,
    needs_review,
    print_review,
    resolve_cities,
    reviewed_countries,
    search_names,
)
from utils import call_nominatim_api, get_athlete_country, get_country_code

NOTES_FILE = "curated/result-notes.csv"


def load_results(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df = df[df["Event"] == "Marathon"].copy()
    df["Date"] = pd.to_datetime(df["Date"], format="%d.%m.%Y")
    df["Year"] = df["Date"].dt.year
    return df


def add_sort_keys(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["Seconds"] = pd.to_timedelta(df["Time"]).dt.total_seconds()
    # Places carry suffixes such as "1f1" or "2.0".
    df["Finish"] = pd.to_numeric(df["Place"].astype(str).str.extract(r"^(\d+)")[0])
    return df


def load_notes(path: str = NOTES_FILE) -> dict[tuple[str, str, str], dict[str, str]]:
    with open(path, encoding="utf-8", newline="") as f:
        return {
            (row["name"], row["city"], row["date"]): {
                "Note": row["note"],
                "Note Source": row["source"],
            }
            for row in csv.DictReader(f)
        }


def to_records(
    df: pd.DataFrame, notes: dict[tuple[str, str, str], dict[str, str]]
) -> list[dict[str, Any]]:
    records = []
    rows: list[dict[str, Any]] = df.to_dict("records")  # type: ignore[assignment]
    for row in rows:
        date = row["Date"].strftime("%Y-%m-%d")
        records.append(
            {
                "Time": row["Time"],
                "Name": row["Name"],
                "Country": get_athlete_country(row["Country"]),
                "City": row["City"],
                "Date": date,
                "Year": row["Year"],
                "Gender": row["Gender"],
                **({"Place": int(row["Finish"])} if row["Finish"] > 1 else {}),
                **notes.get((row["Name"], row["City"], date), {}),
            }
        )
    return records


def get_metadata(
    df: pd.DataFrame, countries: dict[str, str], other_names: dict[str, list[str]]
) -> list[dict[str, Any]]:
    rows = []
    for city, group in df.groupby("City"):
        athletes = group.groupby("Gender")["Name"].nunique()
        rows.append(
            {
                "City": city,
                "People Count": group["Name"].nunique(),
                "Country Count": group["Country"].nunique(),
                "Men": int(athletes.get("Men", 0)),
                "Women": int(athletes.get("Women", 0)),
                "Country": countries.get(str(city)) or get_country_code(str(city)),
                "Other Names": other_names.get(str(city), []),
            }
        )
    return rows


def get_best_times(df: pd.DataFrame) -> pd.DataFrame:
    return df.sort_values(["City", "Gender", "Seconds", "Date"], kind="stable").drop_duplicates(
        ["City", "Gender"]
    )


def get_latest_times(df: pd.DataFrame) -> pd.DataFrame:
    return df.sort_values(
        ["City", "Gender", "Date", "Finish", "Seconds"],
        ascending=[True, True, False, True, True],
        kind="stable",
    ).drop_duplicates(["City", "Gender"])


def get_history(df: pd.DataFrame) -> dict[str, dict[str, Any]]:
    """Per city and gender: the record progression and the fastest result of each year."""
    history: dict[str, dict[str, Any]] = {}
    for (city, gender), group in df.groupby(["City", "Gender"]):
        by_date = group.sort_values(["Date", "Seconds"], kind="stable")
        previous_best = by_date["Seconds"].cummin().shift(fill_value=float("inf"))
        fastest = group.sort_values(["Year", "Seconds", "Date"], kind="stable")
        history.setdefault(str(city), {})[str(gender)] = {
            "Records": by_date[by_date["Seconds"] < previous_best],
            "Years": fastest.drop_duplicates("Year"),
        }
    return history


def history_to_json(
    history: dict[str, dict[str, Any]], notes: dict[tuple[str, str, str], dict[str, str]]
) -> dict[str, Any]:
    redundant = {"City", "Gender", "Year"}
    return {
        city: {
            gender: {
                kind: [
                    {k: v for k, v in record.items() if k not in redundant}
                    for record in to_records(rows, notes)
                ]
                for kind, rows in kinds.items()
            }
            for gender, kinds in genders.items()
        }
        for city, genders in history.items()
    }


def get_coverage(df: pd.DataFrame) -> dict[str, Any]:
    slowest = df.sort_values("Seconds").drop_duplicates("Gender", keep="last")
    return {
        "Results": len(df),
        "First Year": int(df["Year"].min()),
        "Latest Date": df["Date"].max().strftime("%Y-%m-%d"),
        "Slowest": dict(zip(slowest["Gender"], slowest["Time"], strict=True)),
    }


def write_json(data: Any, path: str, indent: int | None = 2) -> bool:
    """Write data and report whether the file changed."""
    separators = (",", ":") if indent is None else None
    # Trailing newline keeps generated files stable under pre-commit's end-of-file-fixer.
    text = json.dumps(data, indent=indent, separators=separators, ensure_ascii=False) + "\n"
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            if f.read() == text:
                return False
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return True


def write_coverage(coverage: dict[str, Any], path: str, data_changed: bool, today: str) -> None:
    """Move the refresh date only with the data, so an unchanged day produces no commit."""
    previous: dict[str, Any] = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            previous = json.load(f)
    refreshed = previous.pop("Refreshed", None)
    if data_changed or refreshed is None or previous != coverage:
        refreshed = today
    write_json({**coverage, "Refreshed": refreshed}, path)


def main(marathon_data: str, output_dir: str) -> None:
    aliases = load_aliases()
    notes = load_notes()
    countries = reviewed_countries(aliases)

    df = add_sort_keys(resolve_cities(load_results(marathon_data), aliases))
    other_names = search_names(df, countries, call_nominatim_api)

    def path(name: str) -> str:
        return os.path.join(output_dir, name)

    changed = [
        write_json(get_metadata(df, countries, other_names), path("marathons.json")),
        write_json(to_records(get_best_times(df), notes), path("best_times.json")),
        write_json(to_records(get_latest_times(df), notes), path("latest_times.json")),
        write_json(history_to_json(get_history(df), notes), path("history.json"), indent=None),
    ]
    today = datetime.now(UTC).strftime("%Y-%m-%d")
    write_coverage(get_coverage(df), path("coverage.json"), any(changed), today)

    print_review(needs_review(df, aliases, call_nominatim_api))


if __name__ == "__main__":
    main(*sys.argv[1:])

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

import pandas as pd

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts")
)

from metadata import (
    add_sort_keys,
    get_best_times,
    get_coverage,
    get_history,
    get_latest_times,
    get_metadata,
    to_records,
    write_coverage,
)


def result(
    name: str, time: str, date: str, gender: str = "Men", place: str = "1"
) -> dict[str, Any]:
    return {
        "City": "Hanoi",
        "Gender": gender,
        "Name": name,
        "Country": "KEN",
        "Time": time,
        "Place": place,
        "Date": pd.Timestamp(date),
        "Year": pd.Timestamp(date).year,
    }


RESULTS = add_sort_keys(
    pd.DataFrame(
        [
            result("Slow winner", "2:11:00", "2020-01-01"),
            result("Record", "2:06:00", "2021-01-01"),
            result("Second in 2021", "2:07:00", "2021-01-01", place="2"),
            result("Tie", "2:06:00", "2024-01-01", place="2f1"),
            result("Winner on places", "2:06:00", "2024-01-01", place="1.0"),
            result("Woman", "2:25:00", "2022-06-01", gender="Women"),
        ]
    )
)


class MetadataTests(unittest.TestCase):
    def test_counts_athletes_per_city(self) -> None:
        rows = get_metadata(RESULTS, {"Hanoi": "vn"}, {"Hanoi": ["Hà Nội"]})
        self.assertEqual(len(rows), 1)
        self.assertEqual((rows[0]["People Count"], rows[0]["Men"], rows[0]["Women"]), (6, 5, 1))
        self.assertEqual(rows[0]["Country"], "vn")
        self.assertEqual(rows[0]["Other Names"], ["Hà Nội"])

    def test_geocodes_cities_without_a_reviewed_country(self) -> None:
        with mock.patch("metadata.get_country_code", return_value="vn") as geocode:
            rows = get_metadata(RESULTS, {}, {})
        geocode.assert_called_once_with("Hanoi")
        self.assertEqual(rows[0]["Country"], "vn")


class BestAndLatestTests(unittest.TestCase):
    def test_a_tied_time_does_not_take_the_record(self) -> None:
        best = get_best_times(RESULTS)
        self.assertEqual(best[best["Gender"] == "Men"]["Name"].tolist(), ["Record"])

    def test_latest_is_the_winner_not_the_first_row(self) -> None:
        latest = get_latest_times(RESULTS)
        self.assertEqual(latest[latest["Gender"] == "Men"]["Name"].tolist(), ["Winner on places"])


class HistoryTests(unittest.TestCase):
    def test_progression_and_yearly_fastest(self) -> None:
        men = get_history(RESULTS)["Hanoi"]["Men"]
        self.assertEqual(men["Records"]["Name"].tolist(), ["Slow winner", "Record"])
        self.assertEqual(men["Years"]["Year"].tolist(), [2020, 2021, 2024])


class RecordsTests(unittest.TestCase):
    def test_attaches_note_to_the_exact_result(self) -> None:
        notes = {
            ("Record", "Hanoi", "2021-01-01"): {"Note": "Stands.", "Note Source": "https://x"}
        }
        noted = [r["Name"] for r in to_records(RESULTS, notes) if "Note" in r]
        self.assertEqual(noted, ["Record"])

    def test_place_is_given_only_to_non_winners(self) -> None:
        places = {r["Name"]: r.get("Place") for r in to_records(RESULTS, {})}
        self.assertEqual(places["Second in 2021"], 2)
        self.assertIsNone(places["Record"])


class CoverageTests(unittest.TestCase):
    def test_reports_slowest_listed_time_per_gender(self) -> None:
        self.assertEqual(get_coverage(RESULTS)["Slowest"], {"Men": "2:11:00", "Women": "2:25:00"})

    def test_refresh_date_moves_only_when_data_changes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "coverage.json"

            def refreshed() -> str:
                return str(json.loads(path.read_text())["Refreshed"])

            write_coverage({"Results": 1}, str(path), True, "2026-01-01")
            write_coverage({"Results": 1}, str(path), False, "2026-01-02")
            self.assertEqual(refreshed(), "2026-01-01")
            write_coverage({"Results": 1}, str(path), True, "2026-01-03")
            self.assertEqual(refreshed(), "2026-01-03")
            write_coverage({"Results": 2}, str(path), False, "2026-01-04")
            self.assertEqual(refreshed(), "2026-01-04")


if __name__ == "__main__":
    unittest.main()

import io
import os
import sys
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import pandas as pd

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts")
)

from review_names import MAX_LISTED, describe, main


class DescribeTests(unittest.TestCase):
    def setUp(self) -> None:
        rows = [
            ("Olympic Stadium", "2012-08-05", "Tiki Gelana", "2:23:07"),
            ("Olympic Stadium", "2012-08-05", "Priscah Jeptoo", "2:23:12"),
            ("Olympic Stadium", "2030-08-05", "New Winner", "2:20:00"),
        ]
        self.df = pd.DataFrame(rows, columns=["Raw City", "Date", "Name", "Time"])
        self.df["Date"] = pd.to_datetime(self.df["Date"])
        self.df["Year"] = self.df["Date"].dt.year

    def test_lists_the_fastest_result_of_each_date(self) -> None:
        self.assertEqual(
            describe(self.df, "Olympic Stadium", lambda _: None),
            [
                "Olympic Stadium: 3 results on 2 dates",
                "  2012-08-05 Tiki Gelana 2:23:07",
                "  2030-08-05 New Winner 2:20:00",
                "  geocoder: nothing",
            ],
        )

    def test_a_name_with_a_year_covers_only_that_year(self) -> None:
        lines = describe(self.df, "Olympic Stadium (2030)", lambda _: None)
        self.assertEqual(lines[0], "Olympic Stadium (2030): 1 results on 1 dates")


class MainTests(unittest.TestCase):
    def report(self, names: list[str]) -> list[str]:
        df = pd.DataFrame(
            {
                "Raw City": names,
                "Date": pd.to_datetime(["2024-01-01"] * len(names)),
                "Year": [2024] * len(names),
                "Name": ["Runner"] * len(names),
                "Time": ["2:10:00"] * len(names),
            }
        )
        out = io.StringIO()
        with (
            patch("review_names.load_aliases", return_value={}),
            patch("review_names.load_results", return_value=df),
            patch("review_names.resolve_cities", return_value=df),
            patch("review_names.needs_review", return_value=names),
            patch("review_names.call_nominatim_api", return_value=None),
            redirect_stdout(out),
        ):
            main("results.csv")
        return out.getvalue().splitlines()

    def test_describes_every_name_when_the_list_is_short(self) -> None:
        lines = self.report(["Venue A", "Venue B"])
        self.assertEqual(lines[0], "2 names to review")
        self.assertIn("Venue A: 1 results on 1 dates", lines)
        self.assertIn("Venue B: 1 results on 1 dates", lines)
        self.assertNotIn("more", lines[-1])

    def test_caps_a_long_list_and_says_how_many_are_left(self) -> None:
        lines = self.report([f"Venue {i}" for i in range(MAX_LISTED + 3)])
        self.assertEqual(lines[0], f"{MAX_LISTED + 3} names to review")
        self.assertEqual(sum("results on" in line for line in lines), MAX_LISTED)
        self.assertEqual(lines[-1], "... 3 more")


if __name__ == "__main__":
    unittest.main()

import os
import sys
import unittest

import pandas as pd

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts")
)

from review_names import describe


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


if __name__ == "__main__":
    unittest.main()

import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class ParserTests(unittest.TestCase):
    def test_last_second_and_first_second_of_next_day(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            rows = [
                {"asin": "A", "overall": 4, "helpful": [0, 0], "unixReviewTime": 86399},
                {"asin": "B", "overall": 3, "unixReviewTime": 86400, "body": "Great!"},
            ]
            (root / "data.json").write_text("null\nbroken\n" + "\n".join(map(json.dumps, rows)), encoding="utf-8")
            script = Path(__file__).resolve().with_name("amazon_reviews_parser.py")
            subprocess.run(
                [sys.executable, str(script), ".", "--start_date", "1970-01-01",
                 "--end_date", "1970-01-01", "--search_text", "great"],
                cwd=root, check=True, capture_output=True,
            )

            def report(name):
                with (root / f"{name}.csv").open(encoding="utf-8", newline="") as stream:
                    return list(csv.reader(stream))[1:]

            self.assertEqual(report("most_popular_products_period"), [["A", "1"]])
            self.assertEqual(report("products_by_rating")[0], ["A", "4.0"])
            self.assertEqual(report("search_results"), [["B", "Great!"]])

    def test_vote_weighting_and_minimum_weight(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            rows = [
                {"asin": "A", "overall": 5, "helpful": [3, 4]},
                {"asin": "A", "overall": 1, "helpful": [0, 0]},
                {"asin": "B", "overall": 3.5},
            ]
            (root / "data.json").write_text("\n".join(map(json.dumps, rows)), encoding="utf-8")
            script = Path(__file__).resolve().with_name("amazon_reviews_parser.py")
            subprocess.run([sys.executable, str(script), "."], cwd=root, check=True, capture_output=True)
            with (root / "products_by_rating.csv").open(encoding="utf-8", newline="") as stream:
                self.assertEqual(list(csv.reader(stream))[1:], [["A", "4.0"], ["B", "3.5"]])

    def test_reversed_dates_fail_before_writing_reports(self):
        with tempfile.TemporaryDirectory() as directory:
            script = Path(__file__).resolve().with_name("amazon_reviews_parser.py")
            result = subprocess.run(
                [sys.executable, str(script), ".", "--start_date", "2024-01-02", "--end_date", "2024-01-01"],
                cwd=directory, capture_output=True,
            )
            self.assertEqual(result.returncode, 2)
            self.assertFalse(list(Path(directory).glob("*.csv")))

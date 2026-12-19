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

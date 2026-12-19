# Amazon Reviews Parser

English · [Русский](README.md)

Turn JSON Lines reviews into CSV reports with Python 3.10+ and the standard library. Rank products by popularity or weighted rating, count reviews in a UTC date range and search review text.

## Reproduce a run

```sh
git clone https://github.com/BIackFIame/amazon_review_parser.git
cd amazon_review_parser
python3 amazon_reviews_parser.py . --start_date 2010-01-01 --end_date 2018-12-31 --search_text great
```

The three included files contain **185,762 reviews**. The date range includes **178,667 reviews**. A case-insensitive search for `great` matches **48,113 reviews** across the full dataset.

| Most reviewed product | Reviews |
| --- | ---: |
| B00CZF8B68 | 574 |
| B0000AZJY6 | 452 |
| B009MA34NY | 377 |

## Supply your own data

Replace the dot with a directory of UTF-8 `.json` files. Put one JSON object per line. The script reads only the top-level files and keeps the parsed data in memory.

```json
{"asin":"DEMO","overall":4,"helpful":[2,0],"unixReviewTime":1609459200,"reviewText":"Great sound"}
```

## Read the reports

The program writes to the current working directory. Only the period report uses the dates. Both endpoints include the full UTC day.

| File | Contents |
| --- | --- |
| `products_by_popularity.csv` | Review count by ASIN |
| `products_by_rating.csv` | Mean rating weighted by the first helpful vote count, with a minimum weight of one |
| `most_popular_products_period.csv` | Counts between the selected dates, defaulting to 2000-01-01 through 2030-12-31 |
| `search_results.csv` | Substring matches in the first nonempty field among `reviewText`, `reviewContent` and `body`, when a search term is supplied |

If a period or search has no matches, its previous CSV may still be on disk. Check the console totals or use a fresh output directory for each run.

## Run the tests

`python3 -m unittest -v` runs the [CLI tests](test_parser.py) with temporary input files. They cover the UTC day boundary, vote weighting, case-insensitive matching, malformed rows and reversed dates.

"""Google rank tracker: where do these keywords rank today?

Usage: python3 serp_tracker.py "web scraping api" "price monitoring tool" --country lt --results 20
Writes output/serp_<date>.csv and appends to output/serp_history.csv.
"""
import argparse
import datetime as dt
from urllib.parse import urlparse

import requests

from common import API, OUT, api_key, write_csv


def search(keyword: str, country: str, results: int) -> list[dict]:
    r = requests.get(
        API + "store/google",
        params={"api_key": api_key(), "search": keyword, "country_code": country, "nb_results": results},
        timeout=120,
    )
    r.raise_for_status()
    today = dt.date.today().isoformat()
    return [
        {
            "date": today,
            "keyword": keyword,
            "country": country,
            "position": item.get("position"),
            "title": item.get("title", ""),
            "domain": urlparse(item.get("url", "")).netloc,
            "url": item.get("url", ""),
        }
        for item in r.json().get("organic_results", [])
    ]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("keywords", nargs="+")
    p.add_argument("--country", default="us")
    p.add_argument("--results", type=int, default=10)
    a = p.parse_args()

    rows = []
    for kw in a.keywords:
        found = search(kw, a.country, a.results)
        print(f"{kw!r}: {len(found)} results")
        rows += found

    write_csv(OUT / f"serp_{dt.date.today().isoformat()}.csv", rows)
    write_csv(OUT / "serp_history.csv", rows, append=True)
    print(f"Saved {len(rows)} rows to {OUT}")


if __name__ == "__main__":
    main()

"""Price and stock tracker: scrape product pages, keep a history, flag changes.

Targets live in targets.json: a list of {"name", "url", "rules"} where "rules" are
ScrapingBee extract_rules (CSS selectors) for one product list page.
Usage: python3 price_tracker.py            (all targets)
       python3 price_tracker.py --only shop1
Writes output/prices_history.csv and output/changes_<date>.csv.
"""
import argparse
import csv
import datetime as dt
import json
from pathlib import Path
from urllib.parse import urljoin

import requests

from common import API, OUT, api_key, write_csv

TARGETS = Path(__file__).parent / "targets.json"
HISTORY = OUT / "prices_history.csv"


def scrape(target: dict) -> list[dict]:
    params = {
        "api_key": api_key(),
        "url": target["url"],
        "extract_rules": json.dumps(target["rules"]),
        "render_js": str(target.get("render_js", False)).lower(),
    }
    if target.get("premium_proxy"):
        params["premium_proxy"] = "true"
    r = requests.get(API, params=params, timeout=180)
    r.raise_for_status()
    now = dt.datetime.now().isoformat(timespec="minutes")
    return [
        {
            "time": now,
            "shop": target["name"],
            "product": (p.get("name") or "").strip(),
            "price": (p.get("price") or "").strip(),
            "in_stock": (p.get("stock") or "").strip(),
            "link": urljoin(target["url"], p.get("link") or ""),
        }
        for p in r.json().get("products", [])
        if p.get("name")
    ]


def last_seen() -> dict:
    """Latest known price and stock per (shop, product)."""
    seen = {}
    if HISTORY.exists():
        with HISTORY.open(encoding="utf-8") as f:
            for row in csv.DictReader(f):
                seen[(row["shop"], row["product"])] = row
    return seen


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--only")
    a = p.parse_args()

    targets = json.loads(TARGETS.read_text())
    if a.only:
        targets = [t for t in targets if t["name"] == a.only]

    before = last_seen()
    rows, changes = [], []
    for t in targets:
        found = scrape(t)
        print(f"{t['name']}: {len(found)} products")
        rows += found
        for r in found:
            old = before.get((r["shop"], r["product"]))
            if old is None:
                changes.append({**r, "change": "new product", "old_price": "", "old_stock": ""})
            elif old["price"] != r["price"] or old["in_stock"] != r["in_stock"]:
                changes.append({**r, "change": "price or stock changed",
                                "old_price": old["price"], "old_stock": old["in_stock"]})

    write_csv(HISTORY, rows, append=True)
    write_csv(OUT / f"changes_{dt.date.today().isoformat()}.csv", changes)
    print(f"{len(rows)} products saved, {len(changes)} changes")


if __name__ == "__main__":
    main()

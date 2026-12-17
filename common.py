"""Shared helpers: API key loading and CSV writing."""
import csv
import os
from pathlib import Path

KEY_FILE = Path.home() / ".config" / "scrapingbee" / "key"
API = "https://app.scrapingbee.com/api/v1/"
OUT = Path(__file__).parent / "output"


def api_key() -> str:
    """Read the key from SCRAPINGBEE_API_KEY or ~/.config/scrapingbee/key. Never printed."""
    key = os.environ.get("SCRAPINGBEE_API_KEY", "").strip()
    if not key and KEY_FILE.exists():
        key = KEY_FILE.read_text().strip()
    if not key:
        raise SystemExit(f"No API key. Put it in {KEY_FILE} or set SCRAPINGBEE_API_KEY.")
    return key


def write_csv(path: Path, rows: list[dict], append: bool = False) -> None:
    if not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    new = not path.exists() or not append
    with path.open("a" if append else "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        if new:
            w.writeheader()
        w.writerows(rows)

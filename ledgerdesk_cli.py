"""Zero-dependency offline bank/card CSV expense categorizer CLI."""
from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

RULES = [
    ("Software", ("adobe", "notion", "figma", "github", "openai", "aws", "slack", "zoom")),
    ("Travel", ("uber", "taxi", "ktx", "airline", "hotel", "parking", "toll")),
    ("Meals", ("starbucks", "cafe", "coffee", "restaurant", "lunch", "dinner")),
    ("Office", ("amazon", "staples", "coupang", "daiso", "paper", "toner")),
    ("Tax & Fees", ("tax", "vat", "fee", "stripe", "paypal")),
]


def decode_csv(path: Path) -> str:
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "utf-8", "cp949", "euc-kr"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def categorize(desc: str) -> str:
    low = desc.lower()
    for cat, kws in RULES:
        if any(k in low for k in kws):
            return cat
    return "Other"


def summarize_csv(text: str) -> dict[str, float]:
    totals: dict[str, float] = {}
    rows = list(csv.reader(ln for ln in text.splitlines() if ln.strip()))
    for row in rows[1:]:
        if len(row) < 3:
            continue
        amt_str = re.sub(r"[^\d.\-]", "", row[2])
        amt = float(amt_str) if amt_str and amt_str != "-" else 0.0
        cat = categorize(row[1])
        totals[cat] = round(totals.get(cat, 0.0) + amt, 2)
    return totals


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Categorize bank/card CSV expenses offline.")
    p.add_argument("csv_file", help="Path to CSV file (Date,Description,Amount)")
    args = p.parse_args(argv)
    totals = summarize_csv(decode_csv(Path(args.csv_file)))
    for cat, val in sorted(totals.items(), key=lambda x: -x[1]):
        print(f"{cat:<14} {val:>10.2f}")
    print(f"{'TOTAL':<14} {sum(totals.values()):>10.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

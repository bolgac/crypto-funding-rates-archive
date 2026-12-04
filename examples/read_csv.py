"""Read data/market.csv using only the standard library."""
from __future__ import annotations

import csv
from pathlib import Path


def main() -> None:
    path = Path(__file__).resolve().parent.parent / "data" / "market.csv"
    with path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        rows = list(reader)

    print(f"rows={len(rows)}")
    print(f"columns={reader.fieldnames}")
    if rows:
        print("first row:")
        for k, v in rows[0].items():
            print(f'  {k} = {v!r}   # null -> ""')


if __name__ == "__main__":
    main()
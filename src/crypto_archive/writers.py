from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
from typing import Iterable

from .models import CSV_FIELDS, SCHEMA_VERSION, MarketRecord


def _envelope(records: Iterable[MarketRecord]) -> dict:
    return {
        "schema_version": SCHEMA_VERSION,
        "generated_at": datetime.now(timezone.utc).strftime(
            "%Y-%m-%dT%H:%M:%SZ"
        ),
        "records": [r.as_dict() for r in records],
    }


def write_json(records: Iterable[MarketRecord], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    envelope = _envelope(records)
    path.write_text(
        json.dumps(envelope, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def write_min_json(records: Iterable[MarketRecord], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    envelope = _envelope(records)
    path.write_text(
        json.dumps(envelope, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )


def write_csv(records: Iterable[MarketRecord], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=CSV_FIELDS,
            quoting=csv.QUOTE_MINIMAL,
            lineterminator="\n",
        )
        writer.writeheader()
        for r in records:
            row = r.as_dict()
            writer.writerow(
                {k: ("" if row.get(k) is None else row[k]) for k in CSV_FIELDS}
            )
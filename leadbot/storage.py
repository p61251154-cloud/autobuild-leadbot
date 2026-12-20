"""Save leads to a CSV file (easy to open in Excel / Google Sheets)."""

from __future__ import annotations

import csv
from pathlib import Path

from .scoring import Lead

FIELDS = [
    "created_at", "name", "phone", "city", "property_type", "bhk",
    "budget_lakh", "timeline_days", "site_visit", "score", "label",
]


def save_lead(lead: Lead, path: Path | str = "leads.csv") -> Path:
    path = Path(path)
    new_file = not path.exists()
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        if new_file:
            writer.writeheader()
        writer.writerow(lead.to_row())
    return path


def load_leads(path: Path | str = "leads.csv") -> list[dict]:
    path = Path(path)
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

"""Property catalogue loading and search."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "data" / "properties.json"


@dataclass(frozen=True)
class Property:
    id: str
    name: str
    city: str
    area: str
    type: str  # flat | plot | villa
    bhk: Optional[int]
    price_lakh: float
    possession: str

    def pretty(self) -> str:
        bhk = f"{self.bhk} BHK " if self.bhk else ""
        return (
            f"{self.name} ({bhk}{self.type.title()}) - {self.area}, {self.city} | "
            f"Rs {self.price_lakh:g} Lakh | Possession: {self.possession}"
        )


def load_properties(path: Path | str = DEFAULT_PATH) -> list[Property]:
    with open(path, encoding="utf-8") as f:
        raw = json.load(f)
    return [Property(**item) for item in raw]


def search(
    properties: list[Property],
    city: Optional[str] = None,
    ptype: Optional[str] = None,
    bhk: Optional[int] = None,
    max_budget_lakh: Optional[float] = None,
    limit: int = 3,
) -> list[Property]:
    """Return properties matching the filters, cheapest first."""
    results = []
    for p in properties:
        if city and p.city.lower() != city.lower():
            continue
        if ptype and p.type != ptype:
            continue
        if bhk and p.bhk and p.bhk != bhk:
            continue
        if max_budget_lakh and p.price_lakh > max_budget_lakh:
            continue
        results.append(p)
    results.sort(key=lambda p: p.price_lakh)
    return results[:limit]

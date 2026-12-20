"""Lead scoring: turn a filled-in lead into a HOT / WARM / COLD label."""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Optional


@dataclass
class Lead:
    name: str = ""
    phone: str = ""
    city: Optional[str] = None
    property_type: Optional[str] = None
    bhk: Optional[int] = None
    budget_lakh: Optional[float] = None
    timeline_days: Optional[int] = None
    site_visit: bool = False
    score: int = 0
    label: str = "COLD"
    created_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))

    def to_row(self) -> dict:
        return asdict(self)


def score_lead(lead: Lead) -> Lead:
    """Score 0-100. Phone + clear requirement + short timeline + site visit => HOT."""
    score = 0
    if lead.phone:
        score += 25
    if lead.city:
        score += 10
    if lead.property_type:
        score += 10
    if lead.budget_lakh:
        score += 15

    if lead.timeline_days is not None:
        if lead.timeline_days <= 30:
            score += 25
        elif lead.timeline_days <= 90:
            score += 15
        elif lead.timeline_days <= 180:
            score += 8

    if lead.site_visit:
        score += 15

    lead.score = min(score, 100)
    if lead.score >= 75:
        lead.label = "HOT"
    elif lead.score >= 45:
        lead.label = "WARM"
    else:
        lead.label = "COLD"
    return lead

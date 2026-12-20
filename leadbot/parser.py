"""Understand Hinglish/English free text: budget, city, BHK, property type, timeline."""

from __future__ import annotations

import re
from typing import Optional

CITIES = ["indore", "bhopal"]

TYPE_WORDS = {
    "flat": ["flat", "apartment", "bhk"],
    "plot": ["plot", "zameen", "land"],
    "villa": ["villa", "bungalow", "house", "ghar", "makaan"],
}

YES_WORDS = ["haan", "han", "ha", "yes", "ok", "okay", "theek", "sure", "bilkul", "zaroor", "y"]
NO_WORDS = ["nahi", "nahin", "no", "na", "mat", "n"]


def parse_budget_lakh(text: str) -> Optional[float]:
    """Return budget in lakh. Understands '50 lakh', '1.2 cr', '45L', '80 lac', '1 crore'."""
    t = text.lower().replace(",", "")
    m = re.search(r"(\d+(?:\.\d+)?)\s*(crore|cr|karod)\b", t)
    if m:
        return float(m.group(1)) * 100
    m = re.search(r"(\d+(?:\.\d+)?)\s*(lakh|lac|lacs|lakhs|l)\b", t)
    if m:
        return float(m.group(1))
    m = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*", t)
    if m:
        value = float(m.group(1))
        # Bare numbers: treat 1-1000 as lakh.
        if 1 <= value <= 1000:
            return value
    return None


def parse_city(text: str) -> Optional[str]:
    t = text.lower()
    for city in CITIES:
        if city in t:
            return city.title()
    return None


def parse_type(text: str) -> Optional[str]:
    t = text.lower()
    for ptype, words in TYPE_WORDS.items():
        if any(re.search(rf"\b{w}\b", t) for w in words):
            return ptype
    return None


def parse_bhk(text: str) -> Optional[int]:
    m = re.search(r"(\d)\s*bhk", text.lower())
    return int(m.group(1)) if m else None


def parse_timeline_days(text: str) -> Optional[int]:
    """Approximate days until purchase: '1 mahine', '3 months', 'abhi', '1 saal'."""
    t = text.lower()
    if any(w in t for w in ["abhi", "turant", "immediately", "asap", "this week", "is hafte"]):
        return 7
    m = re.search(r"(\d+)\s*(din|day|days)", t)
    if m:
        return int(m.group(1))
    m = re.search(r"(\d+)\s*(hafte|hafta|week|weeks)", t)
    if m:
        return int(m.group(1)) * 7
    m = re.search(r"(\d+)\s*(mahine|mahina|month|months|mhine)", t)
    if m:
        return int(m.group(1)) * 30
    m = re.search(r"(\d+)\s*(saal|sal|year|years|yr)", t)
    if m:
        return int(m.group(1)) * 365
    return None


def is_yes(text: str) -> bool:
    tokens = re.findall(r"[a-z]+", text.lower())
    return any(tok in YES_WORDS for tok in tokens)


def is_no(text: str) -> bool:
    tokens = re.findall(r"[a-z]+", text.lower())
    return any(tok in NO_WORDS for tok in tokens)


def parse_phone(text: str) -> Optional[str]:
    """Indian mobile numbers: 10 digits starting 6-9, optional +91 / 0."""
    digits = re.sub(r"[\s\-]", "", text)
    m = re.search(r"(?:\+?91|0)?([6-9]\d{9})\b", digits)
    return m.group(1) if m else None

"""The conversation state machine. No I/O here, so it works with CLI, WhatsApp, web, etc."""

from __future__ import annotations

from typing import Optional

from . import parser
from .properties import Property, load_properties, search
from .scoring import Lead, score_lead

STEPS = ["name", "city", "type", "bhk", "budget", "timeline", "show", "visit", "phone", "done"]


class LeadBot:
    def __init__(self, properties: Optional[list[Property]] = None, company: str = "AutoBuild-xAI"):
        self.properties = properties if properties is not None else load_properties()
        self.company = company
        self.lead = Lead()
        self.step = "name"
        self.finished = False

    # ---- public API -------------------------------------------------------
    def greet(self) -> str:
        return (
            f"Namaste! Main {self.company} ka property assistant hoon. 🏡\n"
            "Aapko ghar/plot dhundhne mein madad karunga. Pehle batayein, aapka naam kya hai?"
        )

    def reply(self, text: str) -> str:
        text = (text or "").strip()
        if self.finished:
            return "Aapki details save ho chuki hain. Hamari team jaldi contact karegi. Dhanyavaad! 🙏"
        handler = getattr(self, f"_step_{self.step}")
        return handler(text)

    # ---- steps ------------------------------------------------------------
    def _step_name(self, text: str) -> str:
        if len(text) < 2:
            return "Kripya apna naam batayein."
        self.lead.name = text.title()
        self.step = "city"
        return f"Nice to meet you, {self.lead.name}! Aap kis sheher mein property dekh rahe hain? (Indore / Bhopal)"

    def _step_city(self, text: str) -> str:
        city = parser.parse_city(text)
        if not city:
            return "Abhi hum Indore aur Bhopal mein kaam karte hain. Inmein se kaunsa sheher chahiye?"
        self.lead.city = city
        self.step = "type"
        return f"{city} badhiya choice hai! Aapko kya chahiye: flat, plot ya villa?"

    def _step_type(self, text: str) -> str:
        ptype = parser.parse_type(text)
        bhk = parser.parse_bhk(text)
        if not ptype and bhk:
            ptype = "flat"
        if not ptype:
            return "Kripya batayein: flat, plot ya villa?"
        self.lead.property_type = ptype
        if bhk:
            self.lead.bhk = bhk
        if ptype == "plot":
            self.step = "budget"
            return "Aapka budget kitna hai? (jaise: 30 lakh ya 1 crore)"
        if self.lead.bhk:
            self.step = "budget"
            return f"{self.lead.bhk} BHK noted. Aapka budget kitna hai? (jaise: 50 lakh ya 1.2 crore)"
        self.step = "bhk"
        return "Kitne BHK chahiye? (1 / 2 / 3 / 4)"

    def _step_bhk(self, text: str) -> str:
        digits = [c for c in text if c.isdigit()]
        if not digits:
            return "Kripya BHK number batayein (1, 2, 3 ya 4)."
        self.lead.bhk = int(digits[0])
        self.step = "budget"
        return "Aapka budget kitna hai? (jaise: 50 lakh ya 1.2 crore)"

    def _step_budget(self, text: str) -> str:
        budget = parser.parse_budget_lakh(text)
        if budget is None:
            return "Budget samajh nahi aaya. Kripya aise likhein: 50 lakh ya 1.2 crore."
        self.lead.budget_lakh = budget
        self.step = "timeline"
        return "Aap kab tak property lena chahte hain? (jaise: 1 mahine mein, 6 mahine, abhi)"

    def _step_timeline(self, text: str) -> str:
        days = parser.parse_timeline_days(text)
        if days is None:
            return "Timeline samajh nahi aayi. Aise batayein: '2 mahine' ya 'abhi'."
        self.lead.timeline_days = days
        self.step = "show"
        return self._show_properties()

    def _show_properties(self) -> str:
        matches = search(
            self.properties,
            city=self.lead.city,
            ptype=self.lead.property_type,
            bhk=self.lead.bhk,
            max_budget_lakh=self.lead.budget_lakh,
        )
        if matches:
            lines = ["Aapke budget mein ye options mil rahe hain:"]
            lines += [f"{i}. {p.pretty()}" for i, p in enumerate(matches, 1)]
            lines.append("\nKya aap inmein se kisi ka site visit karna chahenge? (haan / nahi)")
        else:
            lines = [
                "Abhi exact match nahi mila, lekin hamari team aapke liye options dhundh sakti hai.",
                "Kya aap site visit / call ke liye taiyar hain? (haan / nahi)",
            ]
        self.step = "visit"
        return "\n".join(lines)

    def _step_visit(self, text: str) -> str:
        if parser.is_no(text) and not parser.is_yes(text):
            self.lead.site_visit = False
        elif parser.is_yes(text):
            self.lead.site_visit = True
        else:
            return "Kripya 'haan' ya 'nahi' mein jawab dein."
        self.step = "phone"
        return "Hamari team aapko contact kar sake, iske liye apna 10 digit mobile number share karein."

    def _step_phone(self, text: str) -> str:
        phone = parser.parse_phone(text)
        if not phone:
            return "Mobile number sahi nahi lag raha. Kripya 10 digit ka number bhejein (jaise 98XXXXXXXX)."
        self.lead.phone = phone
        score_lead(self.lead)
        self.step = "done"
        self.finished = True
        return (
            f"Shukriya {self.lead.name}! ✅ Aapki details save ho gayi hain.\n"
            f"Hamari team jaldi aapko +91-{phone} par contact karegi. Dhanyavaad! 🙏"
        )

import csv

from leadbot import parser
from leadbot.bot import LeadBot
from leadbot.properties import load_properties, search
from leadbot.scoring import Lead, score_lead
from leadbot.storage import save_lead


def test_budget_parsing():
    assert parser.parse_budget_lakh("50 lakh") == 50
    assert parser.parse_budget_lakh("1.2 crore") == 120
    assert parser.parse_budget_lakh("2 cr") == 200
    assert parser.parse_budget_lakh("45L") == 45
    assert parser.parse_budget_lakh("kuch bhi") is None


def test_other_parsers():
    assert parser.parse_city("main Indore mein hoon") == "Indore"
    assert parser.parse_type("mujhe 2 BHK chahiye") == "flat"
    assert parser.parse_type("plot lena hai") == "plot"
    assert parser.parse_bhk("3 bhk flat") == 3
    assert parser.parse_timeline_days("2 mahine mein") == 60
    assert parser.parse_timeline_days("abhi") == 7
    assert parser.parse_phone("+91 98765 43210") == "9876543210"
    assert parser.parse_phone("12345") is None


def test_search_respects_budget():
    props = load_properties()
    res = search(props, city="Indore", ptype="flat", max_budget_lakh=50)
    assert res and all(p.price_lakh <= 50 and p.city == "Indore" for p in res)


def test_scoring_hot_and_cold():
    hot = Lead(phone="9876543210", city="Indore", property_type="flat",
               budget_lakh=50, timeline_days=15, site_visit=True)
    assert score_lead(hot).label == "HOT"
    cold = Lead(city="Indore")
    assert score_lead(cold).label == "COLD"


def test_full_conversation_and_csv(tmp_path):
    bot = LeadBot()
    for msg in ["rahul sharma", "Indore", "flat", "2", "50 lakh", "1 mahine", "haan", "98765 43210"]:
        bot.reply(msg)
    assert bot.finished
    assert bot.lead.label in {"HOT", "WARM"}
    out = save_lead(bot.lead, tmp_path / "leads.csv")
    rows = list(csv.DictReader(open(out, encoding="utf-8")))
    assert rows[0]["phone"] == "9876543210"
    assert rows[0]["name"] == "Rahul Sharma"


def test_bot_reprompts_on_bad_input():
    bot = LeadBot()
    bot.reply("Priya")
    assert "Indore" in bot.reply("Delhi")  # unsupported city -> asks again
    assert bot.step == "city"

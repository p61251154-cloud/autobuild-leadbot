# 🏡 AutoBuild-xAI LeadBot

A Hinglish **real estate lead qualification bot** written in pure Python (no external dependencies).
It chats with a property buyer, understands their requirement, suggests matching properties,
**scores the lead (HOT / WARM / COLD)** and saves it to a CSV that opens in Excel / Google Sheets.

Built by **Prince Vishwakarma** · [AutoBuild-xAI](https://github.com/) - AI agents for real estate, all India.

---

## ✨ Features

- 💬 Natural Hinglish conversation (`"50 lakh"`, `"1.2 cr"`, `"2 mahine mein"`, `"abhi"` all understood)
- 🏘️ Property search by city, type (flat / plot / villa), BHK and budget
- 🔥 Automatic lead scoring: **HOT / WARM / COLD**
- 📄 Leads saved to `leads.csv`
- 🔌 Clean design: the bot engine has **no I/O**, so you can plug it into WhatsApp, Telegram, web or voice

## 🚀 Quick start

```bash
git clone https://github.com/<your-username>/autobuild-leadbot.git
cd autobuild-leadbot
python -m leadbot
```

Python 3.9+ required. No `pip install` needed to run the bot.

### Example chat

```
Bot: Namaste! Main AutoBuild-xAI ka property assistant hoon. 🏡
Aap: Rahul Sharma
Bot: Aap kis sheher mein property dekh rahe hain? (Indore / Bhopal)
Aap: Indore
Bot: Aapko kya chahiye: flat, plot ya villa?
Aap: 2 bhk flat
Bot: Aapka budget kitna hai?
Aap: 50 lakh
Bot: Aap kab tak property lena chahte hain?
Aap: 1 mahine mein
Bot: Aapke budget mein ye options mil rahe hain:
     1. Shree Residency (2 BHK Flat) - Vijay Nagar, Indore | Rs 45 Lakh | Possession: Ready
```

## 📊 Lead scoring

| Signal                          | Points |
|---------------------------------|--------|
| Phone number shared             | 25     |
| City / property type / budget   | 10 / 10 / 15 |
| Buying within 30 days           | 25 (90 days: 15, 180 days: 8) |
| Agreed to site visit            | 15     |

`>= 75` = 🔥 HOT, `>= 45` = 🌤️ WARM, otherwise ❄️ COLD.

## 🗂️ Project structure

```
autobuild-leadbot/
├── leadbot/
│   ├── bot.py          # conversation state machine
│   ├── parser.py       # Hinglish text understanding
│   ├── properties.py   # catalogue + search
│   ├── scoring.py      # HOT / WARM / COLD
│   ├── storage.py      # CSV saving
│   └── cli.py          # terminal chat
├── data/properties.json  # sample properties (edit with your own)
└── tests/
```

## 🔧 Use your own properties

Edit `data/properties.json`. Each entry has: `id, name, city, area, type, bhk, price_lakh, possession`.

## 🔌 Plug into WhatsApp (idea)

```python
from leadbot.bot import LeadBot
from leadbot.storage import save_lead

sessions = {}

def on_message(user_id, text):
    bot = sessions.setdefault(user_id, LeadBot())
    answer = bot.reply(text)
    if bot.finished:
        save_lead(bot.lead)
    return answer
```

## 🧪 Run tests

```bash
pip install -r requirements.txt
pytest
```

## 🛣️ Roadmap

- [ ] WhatsApp Cloud API integration
- [ ] LLM-powered free-form answers
- [ ] Google Sheets / CRM sync
- [ ] Voice agent (call-based qualification)

## 📜 License

MIT, see [LICENSE](LICENSE).

# 🏡 AutoBuild-xAI LeadBot

A Hinglish **real estate lead qualification chatbot** (website + terminal) written in Python.
It chats with a property buyer, understands their requirement, suggests matching properties,
**scores the lead (HOT / WARM / COLD)** and saves it to a CSV.

Built by **Prince Vishwakarma** · AutoBuild-xAI, AI agents for real estate, all India.

## ✨ Features

- 💬 Hinglish chat (`"50 lakh"`, `"1.2 cr"`, `"2 mahine mein"`, `"abhi"` all understood)
- 🌐 Web chat page with futuristic UI, ready to deploy
- 🏘️ Property search by city, type, BHK and budget
- 🔥 Automatic lead scoring: HOT / WARM / COLD
- 📋 Private admin page to see all leads: `/admin/leads?key=YOUR_KEY`

## 🚀 One-click deploy on Render (free)

1. Push this repo to GitHub.
2. Go to [render.com](https://render.com) and sign in with GitHub.
3. Click **New +** → **Blueprint** → select this repo → **Apply**.
4. Wait 2-3 minutes. Render gives you a live link like `https://autobuild-leadbot.onrender.com`.
5. Every future change you push to GitHub **auto-deploys**.

Admin key: Render dashboard → your service → **Environment** → `ADMIN_KEY`.

> Note: the free plan sleeps after inactivity (first load takes ~50 sec) and its disk is temporary,
> so `leads.csv` can reset on restart. For permanent storage connect a database or Google Sheets (see roadmap).

## 💻 Run locally

```bash
pip install -r requirements.txt
python app.py            # open http://localhost:5000
python -m leadbot        # terminal chat version
```

## 📊 Lead scoring

| Signal                        | Points |
|-------------------------------|--------|
| Phone number shared           | 25     |
| City / property type / budget | 10 / 10 / 15 |
| Buying within 30 days         | 25 (90 days: 15, 180 days: 8) |
| Agreed to site visit          | 15     |

`>= 75` HOT, `>= 45` WARM, otherwise COLD.

## 🗂️ Structure

```
app.py              # Flask web app + chat UI + API
render.yaml         # one-click deploy config
leadbot/            # bot engine (parser, scoring, search, storage)
data/properties.json  # sample properties, edit with your own
tests/
```

## 🔧 Use your own properties

Edit `data/properties.json`: `id, name, city, area, type, bhk, price_lakh, possession`.

## 🧪 Tests

```bash
pip install -r requirements-dev.txt
pytest
```

## 🛣️ Roadmap

- [ ] WhatsApp Cloud API integration
- [ ] Google Sheets / database lead storage
- [ ] LLM-powered free-form answers
- [ ] Voice agent

## 📜 License

MIT, see [LICENSE](LICENSE).

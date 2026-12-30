"""Web version of AutoBuild-xAI LeadBot (Flask). Run locally: python app.py"""

from __future__ import annotations

import html
import os
import uuid
from collections import OrderedDict

from flask import Flask, Response, jsonify, request

from leadbot.bot import LeadBot
from leadbot.storage import load_leads, save_lead

app = Flask(__name__)

LEADS_CSV = os.environ.get("LEADS_CSV", "leads.csv")
ADMIN_KEY = os.environ.get("ADMIN_KEY", "")
MAX_SESSIONS = 5000
SESSIONS: "OrderedDict[str, LeadBot]" = OrderedDict()


def _get_session(sid: str) -> LeadBot | None:
    bot = SESSIONS.get(sid)
    if bot is not None:
        SESSIONS.move_to_end(sid)
    return bot


PAGE = """<!doctype html>
<html lang="hi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AutoBuild-xAI | Property Assistant</title>
<style>
  :root { --bg:#070b16; --card:#0e1630; --accent:#00e5ff; --accent2:#7c4dff; --text:#e8f1ff; --muted:#8aa0c8; }
  * { box-sizing:border-box; }
  body { margin:0; font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif; background:radial-gradient(circle at 20% 0%,#10204a,var(--bg) 60%); color:var(--text); min-height:100vh; display:flex; align-items:center; justify-content:center; padding:16px; }
  .wrap { width:100%; max-width:560px; height:min(88vh,760px); display:flex; flex-direction:column; background:var(--card); border:1px solid #1d2b57; border-radius:18px; box-shadow:0 0 40px #00e5ff22; overflow:hidden; }
  header { padding:16px 20px; background:linear-gradient(90deg,var(--accent2),var(--accent)); color:#04101f; }
  header h1 { margin:0; font-size:18px; }
  header p { margin:2px 0 0; font-size:12px; opacity:.8; }
  #chat { flex:1; overflow-y:auto; padding:16px; display:flex; flex-direction:column; gap:10px; }
  .msg { max-width:85%; padding:10px 14px; border-radius:14px; line-height:1.45; white-space:pre-wrap; word-wrap:break-word; font-size:15px; }
  .bot { background:#16224a; align-self:flex-start; border-bottom-left-radius:4px; }
  .me { background:linear-gradient(135deg,var(--accent2),#3d5afe); align-self:flex-end; border-bottom-right-radius:4px; }
  form { display:flex; gap:8px; padding:12px; border-top:1px solid #1d2b57; }
  input { flex:1; padding:12px 14px; border-radius:12px; border:1px solid #243566; background:#0a1126; color:var(--text); font-size:15px; outline:none; }
  input:focus { border-color:var(--accent); }
  button { padding:0 18px; border:0; border-radius:12px; background:var(--accent); color:#04101f; font-weight:700; cursor:pointer; }
  button:disabled, input:disabled { opacity:.5; cursor:not-allowed; }
</style>
</head>
<body>
<div class="wrap">
  <header><h1>🏡 AutoBuild-xAI Property Assistant</h1><p>Indore &amp; Bhopal ke best properties, aapke budget mein</p></header>
  <div id="chat"></div>
  <form id="f"><input id="t" autocomplete="off" placeholder="Yahan likhein..." autofocus><button id="b">Bhejein</button></form>
</div>
<script>
const chat = document.getElementById('chat'), f = document.getElementById('f'), t = document.getElementById('t'), b = document.getElementById('b');
let sid = null;
function add(text, who) {
  const d = document.createElement('div');
  d.className = 'msg ' + who;
  d.textContent = text;
  chat.appendChild(d);
  chat.scrollTop = chat.scrollHeight;
}
async function post(url, body) {
  const r = await fetch(url, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body||{})});
  return r.json();
}
(async () => {
  const d = await post('/api/start');
  sid = d.session_id;
  add(d.reply, 'bot');
})();
f.addEventListener('submit', async (e) => {
  e.preventDefault();
  const text = t.value.trim();
  if (!text || !sid) return;
  add(text, 'me');
  t.value = '';
  b.disabled = true;
  try {
    const d = await post('/api/message', {session_id: sid, text});
    add(d.reply, 'bot');
    if (d.finished) { t.disabled = true; b.disabled = true; return; }
  } catch (err) {
    add('Network error. Kripya dobara try karein.', 'bot');
  }
  b.disabled = false;
  t.focus();
});
</script>
</body>
</html>
"""


@app.get("/")
def index():
    return Response(PAGE, mimetype="text/html")


@app.get("/healthz")
def healthz():
    return jsonify(status="ok")


@app.post("/api/start")
def api_start():
    sid = uuid.uuid4().hex
    bot = LeadBot()
    SESSIONS[sid] = bot
    while len(SESSIONS) > MAX_SESSIONS:
        SESSIONS.popitem(last=False)
    return jsonify(session_id=sid, reply=bot.greet(), finished=False)


@app.post("/api/message")
def api_message():
    data = request.get_json(silent=True) or {}
    bot = _get_session(str(data.get("session_id", "")))
    if bot is None:
        return jsonify(reply="Session expire ho gaya. Page refresh karein.", finished=True), 404
    text = str(data.get("text", ""))[:500]
    was_finished = bot.finished
    reply = bot.reply(text)
    if bot.finished and not was_finished:
        save_lead(bot.lead, LEADS_CSV)
    return jsonify(reply=reply, finished=bot.finished)


@app.get("/admin/leads")
def admin_leads():
    """Simple lead table. Needs ADMIN_KEY env var; open /admin/leads?key=YOURKEY"""
    if not ADMIN_KEY or request.args.get("key") != ADMIN_KEY:
        return Response("Not found", status=404)
    rows = load_leads(LEADS_CSV)
    cols = ["created_at", "name", "phone", "city", "property_type", "bhk",
            "budget_lakh", "timeline_days", "site_visit", "score", "label"]
    head = "".join(f"<th>{c}</th>" for c in cols)
    body = "".join(
        "<tr>" + "".join(f"<td>{html.escape(str(r.get(c, '')))}</td>" for c in cols) + "</tr>"
        for r in reversed(rows)
    )
    page = (
        "<!doctype html><meta charset='utf-8'><title>Leads</title>"
        "<style>body{font-family:system-ui;padding:20px}table{border-collapse:collapse}"
        "td,th{border:1px solid #ccc;padding:6px 10px;font-size:14px}th{background:#eee}</style>"
        f"<h2>Leads ({len(rows)})</h2><table><tr>{head}</tr>{body}</table>"
    )
    return Response(page, mimetype="text/html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)

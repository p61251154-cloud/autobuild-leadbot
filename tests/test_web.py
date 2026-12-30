import app as webapp


def _client(tmp_path, monkeypatch):
    monkeypatch.setattr(webapp, "LEADS_CSV", str(tmp_path / "leads.csv"))
    monkeypatch.setattr(webapp, "ADMIN_KEY", "secret")
    webapp.SESSIONS.clear()
    return webapp.app.test_client()


def test_home_and_health(tmp_path, monkeypatch):
    c = _client(tmp_path, monkeypatch)
    assert b"AutoBuild-xAI" in c.get("/").data
    assert c.get("/healthz").get_json() == {"status": "ok"}


def test_full_chat_saves_lead_and_admin_page(tmp_path, monkeypatch):
    c = _client(tmp_path, monkeypatch)
    sid = c.post("/api/start").get_json()["session_id"]
    last = None
    for msg in ["Rahul Sharma", "Indore", "2 bhk flat", "50 lakh", "1 mahine", "haan", "9876543210"]:
        last = c.post("/api/message", json={"session_id": sid, "text": msg}).get_json()
    assert last["finished"] is True
    assert (tmp_path / "leads.csv").exists()
    assert c.get("/admin/leads").status_code == 404
    page = c.get("/admin/leads?key=secret")
    assert page.status_code == 200 and b"9876543210" in page.data


def test_unknown_session(tmp_path, monkeypatch):
    c = _client(tmp_path, monkeypatch)
    r = c.post("/api/message", json={"session_id": "nope", "text": "hi"})
    assert r.status_code == 404

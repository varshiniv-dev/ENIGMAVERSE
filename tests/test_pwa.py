import json
import os


def _login(client):
    client.post("/auth/login", data={"identifier": "agent_one", "password": "Secret123"})


def test_service_worker_is_served_with_the_right_scope(client):
    resp = client.get("/service-worker.js")
    assert resp.status_code == 200
    assert resp.headers["Service-Worker-Allowed"] == "/"
    body = resp.get_data(as_text=True)
    assert "enigma-submit" in body and "enigma-refresh" in body and "push" in body


def test_csrf_token_for_queued_answers_needs_a_login(client):
    assert client.get("/api/csrf-token").status_code == 401
    _login(client)
    data = client.get("/api/csrf-token").get_json()
    assert data["token"]


def test_push_key_is_empty_until_configured(client, monkeypatch):
    monkeypatch.delenv("VAPID_PUBLIC_KEY", raising=False)
    assert client.get("/api/push/key").get_json()["key"] is None
    monkeypatch.setenv("VAPID_PUBLIC_KEY", "BNcRdreALRFXTkOOUHK5NxzIGQAGm6gV-EXAMPLEKEYONLY")
    assert client.get("/api/push/key").get_json()["key"].startswith("BNcRdr")


def test_push_subscription_is_validated_stored_and_removed(app, client):
    _login(client)
    bad = client.post("/api/push/subscribe", json={"endpoint": "http://insecure", "keys": {}})
    assert bad.status_code == 400
    good_body = {"endpoint": "https://push.example.test/abc123", "keys": {"p256dh": "A" * 40, "auth": "B" * 16}}
    assert client.post("/api/push/subscribe", json=good_body).get_json()["ok"] is True
    from database import get_db
    with app.app_context():
        n = get_db().execute("SELECT COUNT(*) AS c FROM push_subscriptions").fetchone()["c"]
    assert n == 1
    client.post("/api/push/unsubscribe", json={"endpoint": good_body["endpoint"]})
    with app.app_context():
        n = get_db().execute("SELECT COUNT(*) AS c FROM push_subscriptions").fetchone()["c"]
    assert n == 0


def test_manifest_lists_real_screenshots_and_shortcuts(client):
    m = client.get("/manifest.json").get_json(force=True)
    assert m["screenshots"] and m["shortcuts"]
    assert {s["form_factor"] for s in m["screenshots"]} == {"wide", "narrow"}
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for shot in m["screenshots"]:
        assert os.path.exists(os.path.join(root, shot["src"].lstrip("/"))), shot["src"]
    assert all(os.path.exists(os.path.join(root, i["src"].lstrip("/"))) for i in m["icons"])


def test_settings_page_has_the_notification_switch(client):
    _login(client)
    page = client.get("/settings").data.decode("utf-8")
    assert 'id="pushToggle"' in page and "push.js" in page


def test_offline_page_explains_saved_answers(client):
    text = client.get("/offline").data.decode("utf-8")
    assert "saved on this device" in text

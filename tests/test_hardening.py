import json
from services.challenge_service import get_safe_challenge_payload
from services.auth_service import authenticate_user, register_user, _FAILED_LOGINS
from database import get_db


def test_safe_payload_hides_vault_digit_and_stage_note(app):
    with app.app_context():
        db = get_db()
        row = db.execute(
            "SELECT * FROM challenges WHERE payload_json LIKE '%vault_digit%' LIMIT 1"
        ).fetchone()
        assert row is not None, "seed should contain a vault stage"
        raw = json.loads(row["payload_json"])
        assert "vault_digit" in raw  # stored server-side
        safe = get_safe_challenge_payload(row)["payload"]
        assert "vault_digit" not in safe
        assert "stage_note" not in safe


def test_login_throttle_is_per_ip_so_others_are_not_locked_out(app):
    _FAILED_LOGINS.clear()
    with app.app_context():
        db = get_db()
        for _ in range(5):
            authenticate_user(db, "agent_one", "wrong", client_ip="1.1.1.1")
        locked, _ = authenticate_user(db, "agent_one", "Secret123", client_ip="1.1.1.1")
        assert locked is None  # attacker's IP is throttled
        ok, err = authenticate_user(db, "agent_one", "Secret123", client_ip="2.2.2.2")
        assert ok is not None and err is None  # legit user from another IP still gets in


def test_production_requires_secret_key(monkeypatch):
    import importlib, config
    import pytest
    # A local .env file may define SECRET_KEY. Stop it being loaded here so the
    # test checks the production rule itself, not the developer's machine.
    monkeypatch.setattr("dotenv.load_dotenv", lambda *args, **kwargs: False)
    monkeypatch.setenv("VERCEL", "1")
    monkeypatch.delenv("SECRET_KEY", raising=False)
    with pytest.raises(RuntimeError):
        importlib.reload(config)
    monkeypatch.delenv("VERCEL", raising=False)
    monkeypatch.undo()
    importlib.reload(config)  # restore dev behaviour


def test_version_endpoint_reports_current_build(client):
    resp = client.get("/version")
    assert resp.status_code == 200
    assert resp.get_json()["version"] == "v21"


def test_manifest_and_android_files_are_served(client):
    m = client.get("/manifest.json")
    assert m.status_code == 200
    data = m.get_json(force=True)
    assert data["display"] == "standalone"
    assert any(i["sizes"] == "512x512" and i["type"] == "image/png" for i in data["icons"])
    a = client.get("/.well-known/assetlinks.json")
    assert a.status_code == 200
    assert a.get_json()[0]["target"]["namespace"] == "android_app"
    assert client.get("/static/icons/icon-512.png").status_code == 200

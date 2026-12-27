from database import get_db
from services.scene_service import DEDUCTION_MIN_CLUES, get_unresolved_leads


def _login(client, user="agent_one", pw="Secret123"):
    client.post("/auth/login", data={"identifier": user, "password": pw})


def _state(client):
    return client.get("/api/scene/state").get_json()


def test_scene_page_renders_for_logged_in_player(client):
    _login(client)
    resp = client.get("/scene/walkthrough")
    assert resp.status_code == 200
    assert b"sceneCanvas" in resp.data


def test_scene_api_requires_login(client):
    assert client.get("/api/scene/state").status_code == 401


def test_inspect_reveals_clue_once_and_rejects_unknown_objects(client):
    _login(client)
    ok = client.post("/api/scene/inspect", json={"hotspot": "logbook"})
    assert ok.status_code == 200
    data = ok.get_json()
    assert data["clue"]["id"] == "c_logbook"
    client.post("/api/scene/inspect", json={"hotspot": "logbook"})
    assert _state(client)["clue_count"] == 1
    bad = client.post("/api/scene/inspect", json={"hotspot": "not_a_thing"})
    assert bad.status_code == 400


def test_locked_interview_option_unlocks_after_evidence(client):
    _login(client)
    refused = client.post("/api/scene/talk", json={"character": "karma", "option": "key"})
    assert refused.status_code == 400
    client.post("/api/scene/inspect", json={"hotspot": "logbook"})
    accepted = client.post("/api/scene/talk", json={"character": "karma", "option": "key"})
    assert accepted.status_code == 200
    assert accepted.get_json()["clue"]["id"] == "c_keys"


def test_deduction_needs_evidence_and_checks_answer_on_server(client):
    _login(client)
    early = client.post("/api/scene/deduce", json={"suspect": "karma"})
    assert early.status_code == 400

    for hs in ["boiler", "logbook", "footprints"][:DEDUCTION_MIN_CLUES]:
        client.post("/api/scene/inspect", json={"hotspot": hs})

    wrong = client.post("/api/scene/deduce", json={"suspect": "elena"}).get_json()
    assert wrong["correct"] is False
    assert _state(client)["solved"] is False

    right = client.post("/api/scene/deduce", json={"suspect": "karma"}).get_json()
    assert right["correct"] is True
    assert _state(client)["solved"] is True


def test_progress_is_per_player(app, client):
    _login(client)
    client.post("/api/scene/inspect", json={"hotspot": "teacup"})
    with app.app_context():
        from services.auth_service import register_user
        register_user(get_db(), "Other Agent", "agent_two", "o@t.local", "Secret123", "player")
    client.get("/auth/logout")
    _login(client, "agent_two", "Secret123")
    assert _state(client)["clue_count"] == 0


def test_fresh_player_has_leads_and_dashboard_shows_them(app, client):
    _login(client)
    with app.app_context():
        db = get_db()
        uid = db.execute("SELECT user_id FROM users WHERE username = 'agent_one'").fetchone()["user_id"]
        leads = get_unresolved_leads(db, uid)
    assert leads, "a fresh player should have open leads"
    assert b"Unresolved Leads" in client.get("/dashboard").data

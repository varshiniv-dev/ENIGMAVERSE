import json
from database import get_db


def _login(client, user="agent_one", pw="Secret123"):
    client.post("/auth/login", data={"identifier": user, "password": pw})


def _id(app, sql, args=()):
    with app.app_context():
        return get_db().execute(sql, args).fetchone()[0]


def test_real_portraits_and_scene_pictures_are_served(client):
    assert client.get("/static/portraits/elena-voss.jpg").status_code == 200
    assert client.get("/static/scenes/sealed-record-corridor.jpg").status_code == 200


def test_a_suspect_with_a_real_portrait_uses_the_picture(app, client):
    from services.art import portrait_for
    assert "/static/portraits/marcus-hale.jpg" in str(portrait_for("Marcus Hale"))
    assert "<svg" in str(portrait_for("Nobody In Particular"))


def test_the_glasshouse_case_can_be_solved(app, client):
    _login(client)
    cid = _id(app, "SELECT challenge_id FROM challenges WHERE title LIKE '%Glasshouse%'")
    answer = json.dumps({"suspect": "hale", "evidence": ["EV-801", "EV-802"]})
    res = client.post(f"/api/challenges/{cid}/submit", json={"answer": answer}).get_json()
    assert res["correct"] is True and res["xp_awarded"] > 0
    page = client.get(f"/challenge/{cid}").data.decode("utf-8")
    assert "Elena Voss" in page and "VICTIM" in page


def test_hidden_archive_is_sealed_then_opens_with_real_progress(app, client):
    _login(client)
    page = client.get("/hidden-archive").data.decode("utf-8")
    assert "0 of 3 areas open" in page
    lost = _id(app, "SELECT room_id FROM rooms WHERE title = 'The Lost Pirate Vault'")
    with app.app_context():
        db = get_db()
        uid = db.execute("SELECT user_id FROM users WHERE username = 'agent_one'").fetchone()[0]
        db.execute("INSERT INTO room_completions (user_id, room_id, total_time_sec, total_attempts, bonus_awarded) VALUES (?, ?, 0, 1, 300)", (uid, lost))
        db.commit()
    page = client.get("/hidden-archive").data.decode("utf-8")
    assert "1 of 3 areas open" in page
    assert "East Conservatory Archive" in page


def test_menu_links_to_the_hidden_archive(client):
    _login(client)
    assert "/hidden-archive" in client.get("/dashboard").data.decode("utf-8")

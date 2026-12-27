import json
from database import get_db


def _login(client, user="agent_one", pw="Secret123"):
    client.post("/auth/login", data={"identifier": user, "password": pw})


def _trial(app, family, order):
    with app.app_context():
        rows = get_db().execute(
            "SELECT challenge_id, payload_json, puzzle_type FROM challenges WHERE payload_json LIKE ?",
            (f'%"series": "{family}"%',),
        ).fetchall()
    for r in rows:
        p = json.loads(r["payload_json"])
        if p["order"] == order:
            return r["challenge_id"], p
    raise AssertionError("trial not found")


def test_series_are_seeded_with_the_right_sizes(app):
    with app.app_context():
        db = get_db()
        for family, expected in [("cipher", 11), ("sequence", 16), ("scramble", 11)]:
            n = db.execute("SELECT COUNT(*) AS c FROM challenges WHERE payload_json LIKE ?",
                           (f'%"series": "{family}"%',)).fetchone()["c"]
            assert n == expected, family


def test_series_seeding_is_idempotent(app):
    with app.app_context():
        db = get_db()
        from scripts.seed_data import seed_puzzle_series
        before = db.execute("SELECT COUNT(*) AS c FROM challenges").fetchone()["c"]
        seed_puzzle_series(db)
        after = db.execute("SELECT COUNT(*) AS c FROM challenges").fetchone()["c"]
        assert before == after


def test_second_trial_is_locked_until_the_first_is_solved(app, client):
    _login(client)
    cid2, _ = _trial(app, "cipher", 2)
    assert client.get(f"/challenge/{cid2}").status_code == 403
    refused = client.post(f"/api/challenges/{cid2}/submit", json={"answer": "x"})
    assert refused.status_code == 403

    cid1, _ = _trial(app, "cipher", 1)
    assert client.get(f"/challenge/{cid1}").status_code == 200
    solved = client.post(f"/api/challenges/{cid1}/submit", json={"answer": "MEET AT THE PIER"}).get_json()
    assert solved["correct"] is True

    assert client.get(f"/challenge/{cid2}").status_code == 200
    ok = client.post(f"/api/challenges/{cid2}/submit", json={"answer": "x"})
    assert ok.status_code == 200


def test_series_page_and_lists_hide_series_trials(app, client):
    _login(client)
    page = client.get("/series")
    assert page.status_code == 200
    assert b"Cipher Chain" in page.data and b"Pattern Run" in page.data and b"Scramble Vault" in page.data
    listing = client.get("/puzzles").data.decode("utf-8")
    assert "Cipher Chain 02" not in listing
    choice = client.get("/play/puzzles").data.decode("utf-8")
    assert "Cipher Chain" not in choice


def test_soundtrack_is_loaded_on_every_page_and_hooked_to_clues(app, client):
    _login(client)
    page = client.get("/dashboard").data.decode("utf-8")
    assert page.count("score.js") == 1
    assert "data-ambience-toggle" in page
    scene = client.get("/scene/walkthrough").data.decode("utf-8")
    assert "Score.sting('clue')" in scene and "Score.sting('wrong')" in scene
    case = client.get("/challenge/" + str(_trial(app, "cipher", 1)[0])).data.decode("utf-8")
    assert "no-copy" in case

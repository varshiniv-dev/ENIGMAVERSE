from datetime import date, timedelta

from database import get_db
from services.feature_service import (
    TECHNIQUE_NOTES,
    get_daily_puzzle,
    get_technique_note,
    NOTE_MAX_CHARS,
)


def _login(client):
    client.post("/auth/login",
                data={"identifier": "agent_one", "password": "Secret123"})


def _puzzle(app):
    with app.app_context():
        db = get_db()
        return db.execute(
            """SELECT ch.challenge_id, ch.puzzle_type FROM challenges ch
               JOIN categories cat ON ch.category_id = cat.category_id
               WHERE cat.category_name = 'Puzzle Dimension' AND ch.room_id IS NULL
                 AND ch.puzzle_type != 'detective_case' LIMIT 1"""
        ).fetchone()


def test_every_puzzle_type_has_a_technique_note(app):
    with app.app_context():
        db = get_db()
        types = {r["puzzle_type"] for r in db.execute(
            "SELECT DISTINCT puzzle_type FROM challenges WHERE puzzle_type != 'detective_case'"
        ).fetchall()}
    missing = [t for t in types if t not in TECHNIQUE_NOTES]
    assert missing == [], f"No technique note for: {missing}"
    for note in TECHNIQUE_NOTES.values():
        assert note["technique"] and note["why"] and note["tip"]


def test_daily_puzzle_is_stable_within_a_day_and_rotates(app):
    with app.app_context():
        db = get_db()
        start = date(2026, 1, 1)
        same_day_a = get_daily_puzzle(db, start)
        same_day_b = get_daily_puzzle(db, start)
        assert same_day_a["challenge_id"] == same_day_b["challenge_id"]
        seen = {get_daily_puzzle(db, start + timedelta(days=i))["challenge_id"] for i in range(30)}
        assert len(seen) > 1


def test_bookmark_toggle_and_journal_page(app, client):
    _login(client)
    cid, _ = _puzzle(app)
    client.post(f"/challenge/{cid}/bookmark")
    with app.app_context():
        db = get_db()
        assert db.execute("SELECT COUNT(*) c FROM bookmarks WHERE challenge_id = ?", (cid,)).fetchone()["c"] == 1
    journal = client.get("/journal")
    assert journal.status_code == 200
    assert b"Saved for later" in journal.data
    client.post(f"/challenge/{cid}/bookmark")
    with app.app_context():
        db = get_db()
        assert db.execute("SELECT COUNT(*) c FROM bookmarks WHERE challenge_id = ?", (cid,)).fetchone()["c"] == 0


def test_notes_save_and_reject_overlong_text(app, client):
    _login(client)
    cid, _ = _puzzle(app)
    client.post(f"/challenge/{cid}/note", data={"note": "Check the shift first"})
    page = client.get(f"/challenge/{cid}")
    assert b"Check the shift first" in page.data

    client.post(f"/challenge/{cid}/note", data={"note": "x" * (NOTE_MAX_CHARS + 1)})
    with app.app_context():
        db = get_db()
        row = db.execute("SELECT note FROM journal_notes WHERE challenge_id = ?", (cid,)).fetchone()
        assert row is not None and row["note"] == "Check the shift first"


def test_technique_note_only_appears_after_solving(app, client):
    _login(client)
    cid, ptype = _puzzle(app)
    before = client.get(f"/challenge/{cid}")
    assert b"TECHNIQUE:" not in before.data

    with app.app_context():
        db = get_db()
        db.execute(
            """INSERT INTO progress (user_id, challenge_id, status, completed_at, score_awarded)
               SELECT user_id, ?, 'completed', datetime('now'), 10 FROM users WHERE username = 'agent_one'
               ON CONFLICT(user_id, challenge_id) DO UPDATE SET status = 'completed'""",
            (cid,),
        )
        db.commit()
    after = client.get(f"/challenge/{cid}")
    assert b"TECHNIQUE:" in after.data
    assert get_technique_note(ptype)["technique"].upper().encode() in after.data


def test_journal_requires_login(client):
    resp = client.get("/journal")
    assert resp.status_code == 302


def test_dashboard_shows_daily_briefing(app, client):
    _login(client)
    resp = client.get("/dashboard")
    assert resp.status_code == 200
    assert b"DAILY PRIORITY BRIEFING" in resp.data

from datetime import timezone, datetime, timedelta
from database import get_db
from services.validation_service import generate_salt, hash_answer


def test_all_seeded_challenges_render_without_error(app, client):
    client.post("/auth/login",
                data={"identifier": "agent_one", "password": "Secret123"})

    with app.app_context():
        db = get_db()
        # Only test unlocked challenges (room_id IS NULL or stage_no == 1)
        rows = db.execute(
            "SELECT challenge_id, title FROM challenges WHERE is_active = 1 AND (room_id IS NULL OR stage_no = 1) AND payload_json NOT LIKE '%\"series\"%' AND (room_id IS NULL OR room_id NOT IN (SELECT room_id FROM rooms WHERE title = 'The Captain''s Ledger'))"
        ).fetchall()

    assert len(rows) >= 20
    for r in rows:
        res = client.get(f"/challenge/{r['challenge_id']}")
        assert res.status_code == 200, f"Failed to render {r['title']}"


def test_server_timer_enforcement_and_leaderboard_privacy(app, client):
    client.post("/auth/login",
                data={"identifier": "agent_one", "password": "Secret123"})

    # Verify leaderboard does not leak private email addresses
    lb = client.get("/leaderboard")
    assert lb.status_code == 200
    assert b"agent1@test.local" not in lb.data

    # Create a timed challenge (10s limit) and simulate an expired timestamp in SQLite
    with app.app_context():
        db = get_db()
        salt = generate_salt()
        ans_hash = hash_answer("TIMEROK", salt)
        cur = db.execute(
            """
            INSERT INTO challenges (
                category_id, title, description, difficulty, puzzle_type,
                payload_json, answer_hash, salt, base_xp, time_limit_sec, is_active
            ) VALUES (2, 'Timed Trial', 'Fast test', 'Easy', 'riddle',
                      '{"riddle":"Type TIMEROK","prompt":"Answer:"}', ?, ?, 50, 10, 1)
            """,
            (ans_hash, salt),
        )
        cid = cur.lastrowid
        uid = db.execute(
            "SELECT user_id FROM users WHERE username = 'agent_one'").fetchone()["user_id"]
        expired_time = (datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(seconds=25)
                        ).strftime("%Y-%m-%d %H:%M:%S")
        db.execute(
            "INSERT INTO progress (user_id, challenge_id, status, started_at) VALUES (?, ?, 'in_progress', ?)",
            (uid, cid, expired_time),
        )
        db.commit()

    res = client.post(
        f"/api/challenges/{cid}/submit", json={"answer": "TIMEROK"})
    assert res.status_code == 400
    assert res.get_json()["timed_out"] is True

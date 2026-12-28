from database import get_db


def test_redacted_requires_login(client):
    assert client.get("/redacted").status_code == 302
    assert client.post("/api/redacted/memo-01/submit", json={"guesses": {}}).status_code == 401


def test_redacted_declassification_and_secret_gating(app, client):
    with app.app_context():
        db = get_db()
        db.execute(
            "INSERT INTO users (full_name, username, email, password_hash, role) VALUES (?, ?, ?, ?, ?)",
            ("Redacted Agent", "redacted_agent", "redacted@example.com", "pw", "player"),
        )
        db.commit()
        uid = db.execute("SELECT user_id FROM users WHERE username = 'redacted_agent'").fetchone()["user_id"]

    with client.session_transaction() as sess:
        sess["user_id"] = uid
        sess["username"] = "redacted_agent"
        sess["role"] = "player"

    page = client.get("/redacted")
    assert page.status_code == 200
    html = page.get_data(as_text=True)
    assert "Sub-Basement Transfer Order" in html
    assert "[REDACTED-1]" in html
    assert "OBSIDIAN" not in html  # answer must not leak before solving

    wrong = client.post("/api/redacted/memo-01/submit", json={"guesses": {"b1": "WRONG", "b2": "NOPE"}}).get_json()
    assert wrong["correct"] is False

    right = client.post("/api/redacted/memo-01/submit", json={"guesses": {"b1": "vault", "b2": "door"}}).get_json()
    assert right["correct"] is True
    assert "VAULT" in right["unredacted_text"]
    assert "DOOR" in right["unredacted_text"]

    assert client.post("/api/redacted/does-not-exist/submit", json={"guesses": {}}).status_code == 404

    with app.app_context():
        row = get_db().execute(
            "SELECT 1 FROM activity_logs WHERE user_id = ? AND action = ?",
            (uid, "Declassified Redacted File: MEMO-01"),
        ).fetchone()
        assert row is not None

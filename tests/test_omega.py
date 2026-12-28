from database import get_db


def test_omega_requires_login(client):
    resp = client.get("/omega")
    assert resp.status_code == 302


def test_omega_progression_and_secret_gating(app, client):
    with app.app_context():
        db = get_db()
        db.execute(
            "INSERT INTO users (full_name, username, email, password_hash, role) VALUES (?, ?, ?, ?, ?)",
            ("Omega Agent", "omega_agent", "omega@example.com", "pw", "player"),
        )
        db.commit()
        uid = db.execute("SELECT user_id FROM users WHERE username = 'omega_agent'").fetchone()["user_id"]
        c1 = db.execute(
            "SELECT challenge_id FROM challenges WHERE title = 'Case #01: The Missing Prototype'"
        ).fetchone()["challenge_id"]

    with client.session_transaction() as sess:
        sess["user_id"] = uid
        sess["username"] = "omega_agent"
        sess["role"] = "player"

    # Initial state: Chapter 1 open, secret fragment not leaked.
    page = client.get("/omega")
    assert page.status_code == 200
    html = page.get_data(as_text=True)
    assert "The Missing File" in html
    assert "The Omega Protocol" in html
    assert "SILENCE" not in html
    assert "BEGINS" not in html

    # Locked chapter detail stays redacted.
    locked = client.get("/omega/chapter/2")
    assert locked.status_code == 200
    assert "Dossier Sealed" in locked.get_data(as_text=True)
    assert "BEGINS" not in locked.get_data(as_text=True)

    # Invalid chapter redirects cleanly.
    assert client.get("/omega/chapter/99").status_code == 302

    # Completing Case #01 unlocks Chapter 2 and reveals Chapter 1 fragment.
    with app.app_context():
        db = get_db()
        db.execute(
            "INSERT INTO progress (user_id, challenge_id, status, score_awarded) VALUES (?, ?, 'completed', 100)",
            (uid, c1),
        )
        db.commit()

    page2 = client.get("/omega")
    assert page2.status_code == 200
    html2 = page2.get_data(as_text=True)
    assert "SILENCE" in html2
    assert "BEGINS" not in html2

    ch2 = client.get("/omega/chapter/2")
    assert ch2.status_code == 200
    assert "FIELD BRIEFING" in ch2.get_data(as_text=True)

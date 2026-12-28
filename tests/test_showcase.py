from database import get_db


def test_showcase_requires_login(client):
    assert client.get("/showcase").status_code == 302
    assert client.get("/showcase/doc/incident-report").status_code == 302
    assert client.post("/api/showcase/accuse", json={"suspect": "marcus"}).status_code == 401


def test_showcase_dossier_gating_and_accusation(app, client):
    with app.app_context():
        db = get_db()
        db.execute(
            "INSERT INTO users (full_name, username, email, password_hash, role) VALUES (?, ?, ?, ?, ?)",
            ("Showcase Agent", "showcase_agent", "showcase@example.com", "pw", "player"),
        )
        db.commit()
        uid = db.execute("SELECT user_id FROM users WHERE username = 'showcase_agent'").fetchone()["user_id"]

    with client.session_transaction() as sess:
        sess["user_id"] = uid
        sess["username"] = "showcase_agent"
        sess["role"] = "player"

    page = client.get("/showcase")
    assert page.status_code == 200
    assert "The Last Bell at Glasshouse Manor" in page.get_data(as_text=True)

    # Readable doc renders official printable sheet
    doc = client.get("/showcase/doc/incident-report")
    assert doc.status_code == 200
    assert "INC-2026-0419" in doc.get_data(as_text=True)

    # Final report stays sealed before solving
    sealed = client.get("/showcase/doc/final-report")
    assert sealed.status_code == 200
    assert "SEALED" in sealed.get_data(as_text=True)
    assert "MARCUS HALE" not in sealed.get_data(as_text=True)

    # Wrong accusation fails cleanly
    wrong = client.post("/api/showcase/accuse", json={"suspect": "nadia", "evidence": ["EV-01"]}).get_json()
    assert wrong["correct"] is False

    # Right accusation solves & unlocks DOC-08
    right = client.post("/api/showcase/accuse", json={"suspect": "marcus", "evidence": ["EV-01", "EV-04"]}).get_json()
    assert right["correct"] is True

    unlocked = client.get("/showcase/doc/final-report")
    assert unlocked.status_code == 200
    assert "MARCUS HALE" in unlocked.get_data(as_text=True)

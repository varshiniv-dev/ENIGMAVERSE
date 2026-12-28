from database import get_db


def test_terminal_requires_login(client):
    assert client.get("/terminal").status_code == 302
    assert client.post("/api/terminal/exec", json={"command": "help"}).status_code == 401


def test_terminal_commands_and_secret_decrypt(app, client):
    with app.app_context():
        db = get_db()
        db.execute(
            "INSERT INTO users (full_name, username, email, password_hash, role) VALUES (?, ?, ?, ?, ?)",
            ("Relay Agent", "relay_agent", "relay@example.com", "pw", "player"),
        )
        db.commit()
        uid = db.execute("SELECT user_id FROM users WHERE username = 'relay_agent'").fetchone()["user_id"]

    with client.session_transaction() as sess:
        sess["user_id"] = uid
        sess["username"] = "relay_agent"
        sess["role"] = "player"

    assert client.get("/terminal").status_code == 200

    ls_res = client.post("/api/terminal/exec", json={"command": "ls"}).get_json()
    assert "omega_override.enc" in ls_res["output"]

    cat_res = client.post("/api/terminal/exec", json={"command": "cat cipher_note.txt"}).get_json()
    assert "REVLGLDQ" in cat_res["output"]

    bad = client.post("/api/terminal/exec", json={"command": "decrypt WRONG"}).get_json()
    assert bad["tone"] == "error"

    ok = client.post("/api/terminal/exec", json={"command": "decrypt OBSIDIAN"}).get_json()
    assert ok["tone"] == "success"
    assert "HIDDEN ARCHIVE UNSEALED" in ok["output"]

    with app.app_context():
        logged = get_db().execute(
            "SELECT 1 FROM activity_logs WHERE user_id = ? AND action = ?",
            (uid, "Unlocked Hidden Archive via Relay Terminal"),
        ).fetchone()
        assert logged is not None

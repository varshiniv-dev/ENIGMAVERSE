from database import get_db


def test_admin_access_control_and_challenge_creation(app, client):
    # Normal player blocked from admin
    client.post("/auth/login",
                data={"identifier": "agent_one", "password": "Secret123"})
    assert client.get("/admin/").status_code == 403
    client.get("/auth/logout")

    # Admin login succeeds
    client.post("/auth/login",
                data={"identifier": "admin_boss", "password": "AdminPass123"})
    overview = client.get("/admin/")
    assert overview.status_code == 200

    # Password hashes never appear in user management page
    users_page = client.get("/admin/users").data.decode("utf-8")
    assert "pbkdf2:" not in users_page
    assert "scrypt:" not in users_page

    # Create a new challenge via Admin panel
    create_res = client.post(
        "/admin/challenges",
        data={
            "action": "create",
            "title": "Director Test Cipher",
            "description": "Verify admin challenge pipeline.",
            "category_id": 2,
            "difficulty": "Easy",
            "puzzle_type": "riddle",
            "clue_text": "What has keys but opens no locks?",
            "prompt_text": "Enter answer:",
            "answer": "PIANO",
            "aliases": "A PIANO",
            "base_xp": 50,
            "hint1": "Musical instrument.",
            "hint2": "Black and white keys.",
            "hint3": "Starts with P.",
        },
        follow_redirects=True,
    )
    assert create_res.status_code == 200
    assert b"Director Test Cipher" in create_res.data

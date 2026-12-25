from database import get_db


def login_agent(client):
    client.post("/auth/login",
                data={"identifier": "agent_one", "password": "Secret123"})


def test_answer_never_exposed_and_validation_works(app, client):
    login_agent(client)
    with app.app_context():
        ch = get_db().execute(
            "SELECT challenge_id, answer_hash, salt FROM challenges WHERE puzzle_type = 'riddle'"
        ).fetchone()
        cid = ch["challenge_id"]
        ans_hash = ch["answer_hash"]

    page = client.get(f"/challenge/{cid}")
    assert page.status_code == 200
    html = page.data.decode("utf-8")
    assert "ECHO" not in html
    assert ans_hash not in html

    # Wrong submission
    wrong = client.post(
        f"/api/challenges/{cid}/submit", json={"answer": "SHADOW"})
    assert wrong.status_code == 200
    assert wrong.get_json()["correct"] is False

    # Case-insensitive & alias submission
    right = client.post(
        f"/api/challenges/{cid}/submit", json={"answer": "  echo  "})
    data = right.get_json()
    assert data["correct"] is True
    assert data["xp_awarded"] > 0

    # Duplicate submission rejected
    dup = client.post(f"/api/challenges/{cid}/submit", json={"answer": "ECHO"})
    assert dup.status_code == 409


def test_progressive_hints_order(app, client):
    login_agent(client)
    with app.app_context():
        cid = get_db().execute(
            "SELECT challenge_id FROM challenges WHERE puzzle_type = 'riddle'"
        ).fetchone()["challenge_id"]

    h1 = client.post(f"/api/challenges/{cid}/hint").get_json()
    assert h1["ok"] is True
    assert h1["hints_used"] == 1

    h2 = client.post(f"/api/challenges/{cid}/hint").get_json()
    assert h2["hints_used"] == 2

    h3 = client.post(f"/api/challenges/{cid}/hint").get_json()
    assert h3["hints_used"] == 3

    h4 = client.post(f"/api/challenges/{cid}/hint")
    assert h4.status_code == 400

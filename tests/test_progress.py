from database import get_db


def test_vault_sequential_unlock_and_4729_code(app, client):
    client.post("/auth/login",
                data={"identifier": "agent_one", "password": "Secret123"})
    with app.app_context():
        db = get_db()
        room = db.execute(
            "SELECT room_id FROM rooms WHERE title = 'The Lost Pirate Vault'").fetchone()
        room_id = room["room_id"]
        stages = db.execute(
            "SELECT challenge_id, stage_no FROM challenges WHERE room_id = ? ORDER BY stage_no ASC",
            (room_id,),
        ).fetchall()

    # Stage 2 must be locked before Stage 1 is completed
    assert client.get(
        f"/challenge/{stages[1]['challenge_id']}").status_code == 403

    # Final vault code must fail before stages are solved
    premature = client.post(
        f"/api/vault/{room_id}/unlock", json={"code": "4729"})
    assert premature.status_code == 403

    # Solve all 4 stages in sequence
    stage_answers = [
        "LOOK UNDER THE LIBRARY",
        "SEVEN",
        "2",
        "Chest Gamma",
    ]
    for stg, ans in zip(stages, stage_answers):
        res = client.post(
            f"/api/challenges/{stg['challenge_id']}/submit", json={"answer": ans})
        assert res.get_json()["correct"] is True

    # Wrong master code rejected
    bad_code = client.post(
        f"/api/vault/{room_id}/unlock", json={"code": "1234"})
    assert bad_code.get_json()["correct"] is False

    # Correct master code 4729 unseals vault
    good_code = client.post(
        f"/api/vault/{room_id}/unlock", json={"code": "4729"})
    payload = good_code.get_json()
    assert payload["correct"] is True
    assert payload["xp_awarded"] == 300

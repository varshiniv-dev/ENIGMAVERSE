from database import get_db


def test_reflection_lifecycle_privacy_and_editing(app, client):
    # Login as agent_one
    client.post("/auth/login",
                data={"identifier": "agent_one", "password": "Secret123"})

    with app.app_context():
        db = get_db()
        ch = db.execute(
            "SELECT challenge_id FROM challenges WHERE puzzle_type = 'riddle'"
        ).fetchone()
        cid = ch["challenge_id"]

    sample_payload = {
        "what_learned": "Lateral thinking helps decode acoustic metaphors.",
        "approach_used": "Analyzed each sensory clue line by line.",
        "most_challenging": "Ruling out wind instruments before landing on echo.",
        "difficulty_rating": 2,
        "enjoyment_rating": 5,
        "improved_logic": "Yes, significantly.",
        "solve_similar": "Definitely.",
        "comments": "Atmospheric riddle!",
    }

    # Cannot submit reflection before solving
    early = client.post(f"/challenge/{cid}/reflect", json=sample_payload)
    assert early.status_code == 400
    assert early.get_json()["success"] is False

    # Solve the puzzle first
    solve = client.post(
        f"/api/challenges/{cid}/submit", json={"answer": "ECHO"})
    solve_data = solve.get_json()
    assert solve_data["correct"] is True
    assert solve_data["already_reflected"] is False

    # Submit valid reflection
    created = client.post(f"/challenge/{cid}/reflect", json=sample_payload)
    created_data = created.get_json()
    assert created.status_code == 200
    assert created_data["success"] is True
    ref_id = created_data["reflection"]["reflection_id"]

    # Duplicate reflection for same puzzle must be blocked
    dup = client.post(f"/challenge/{cid}/reflect", json=sample_payload)
    assert dup.status_code == 400
    assert "already submitted" in dup.get_json()["message"].lower()

    # Owner can edit their own reflection
    edited_payload = dict(
        sample_payload, what_learned="Updated acoustic deduction insight.")
    edit_ok = client.post(
        f"/profile/reflections/{ref_id}/edit", json=edited_payload)
    assert edit_ok.status_code == 200
    assert edit_ok.get_json(
    )["reflection"]["what_learned"] == "Updated acoustic deduction insight."

    # Another player (admin_boss / second user) cannot edit agent_one's reflection
    client.get("/auth/logout")
    client.post("/auth/login",
                data={"identifier": "admin_boss", "password": "AdminPass123"})
    forbidden_edit = client.post(
        f"/profile/reflections/{ref_id}/edit", json=edited_payload)
    assert forbidden_edit.status_code == 403

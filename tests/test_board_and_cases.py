import json
from database import get_db


def _login(client, user="agent_one", pw="Secret123"):
    client.post("/auth/login", data={"identifier": user, "password": pw})


def _case_id(app, title_part="Lighthouse"):
    with app.app_context():
        return get_db().execute(
            "SELECT challenge_id FROM challenges WHERE title LIKE ?", (f"%{title_part}%",)
        ).fetchone()["challenge_id"]


def test_new_hand_written_case_is_seeded_once(app):
    with app.app_context():
        db = get_db()
        rows = db.execute("SELECT COUNT(*) AS c FROM challenges WHERE title LIKE '%Lighthouse%'").fetchone()
        assert rows["c"] == 1
        from scripts.seed_data import seed_new_cases
        seed_new_cases(db)  # running again must not duplicate it
        again = db.execute("SELECT COUNT(*) AS c FROM challenges WHERE title LIKE '%Lighthouse%'").fetchone()
        assert again["c"] == 1


def test_new_case_can_be_solved_with_the_correct_deduction(app, client):
    _login(client)
    cid = _case_id(app)
    answer = json.dumps({"suspect": "tomas", "evidence": ["EV-401", "EV-402"]})
    res = client.post(f"/api/challenges/{cid}/submit", json={"answer": answer}).get_json()
    assert res["correct"] is True
    assert res["xp_awarded"] > 0


def test_new_case_rejects_a_wrong_suspect(app, client):
    _login(client)
    cid = _case_id(app)
    answer = json.dumps({"suspect": "nell", "evidence": ["EV-401", "EV-402"]})
    res = client.post(f"/api/challenges/{cid}/submit", json={"answer": answer}).get_json()
    assert res["correct"] is False


def test_board_pins_links_and_persists_between_requests(app, client):
    _login(client)
    cid = _case_id(app)
    assert client.get(f"/api/challenges/{cid}/board").get_json() == {"pins": [], "links": []}

    pin_a = client.post(f"/api/challenges/{cid}/board/pin", json={"evidence": "EV-401", "pinned": True})
    assert pin_a.status_code == 200
    client.post(f"/api/challenges/{cid}/board/pin", json={"evidence": "EV-402", "pinned": True})
    link = client.post(f"/api/challenges/{cid}/board/link", json={"a": "EV-402", "b": "EV-401"})
    assert link.status_code == 200
    # Links are stored in a fixed order, so the same pair is never saved twice
    client.post(f"/api/challenges/{cid}/board/link", json={"a": "EV-401", "b": "EV-402"})
    state = client.get(f"/api/challenges/{cid}/board").get_json()
    assert state["pins"] == ["EV-401", "EV-402"]
    assert state["links"] == [["EV-401", "EV-402"]]

    # The case page shows the saved board when the player comes back
    page = client.get(f"/challenge/{cid}")
    assert page.status_code == 200
    assert b"EV-401" in page.data and b"boardStrings" in page.data


def test_board_rejects_evidence_outside_the_case(app, client):
    _login(client)
    cid = _case_id(app)
    bad_pin = client.post(f"/api/challenges/{cid}/board/pin", json={"evidence": "EV-999", "pinned": True})
    assert bad_pin.status_code == 400
    self_link = client.post(f"/api/challenges/{cid}/board/link", json={"a": "EV-401", "b": "EV-401"})
    assert self_link.status_code == 400
    outside = client.post(f"/api/challenges/{cid}/board/link", json={"a": "EV-401", "b": "EV-777"})
    assert outside.status_code == 400


def test_unpinning_removes_its_strings_and_clear_wipes_everything(app, client):
    _login(client)
    cid = _case_id(app)
    client.post(f"/api/challenges/{cid}/board/link", json={"a": "EV-101", "b": "EV-102"})  # not in this case: rejected
    client.post(f"/api/challenges/{cid}/board/link", json={"a": "EV-401", "b": "EV-403"})
    client.post(f"/api/challenges/{cid}/board/pin", json={"evidence": "EV-401", "pinned": False})
    state = client.get(f"/api/challenges/{cid}/board").get_json()
    assert "EV-401" not in state["pins"]
    assert ["EV-401", "EV-403"] not in state["links"]

    cleared = client.post(f"/api/challenges/{cid}/board/clear", json={}).get_json()
    assert cleared == {"pins": [], "links": []}


def test_board_is_private_to_each_player(app, client):
    _login(client)
    cid = _case_id(app)
    client.post(f"/api/challenges/{cid}/board/pin", json={"evidence": "EV-403", "pinned": True})
    client.get("/auth/logout")
    from services.auth_service import register_user
    with app.app_context():
        register_user(get_db(), "Second Agent", "agent_two", "two@test.local", "Secret123", role="player")
    _login(client, "agent_two")
    assert client.get(f"/api/challenges/{cid}/board").get_json()["pins"] == []


def test_board_api_requires_login(app, client):
    cid = _case_id(app)
    assert client.get(f"/api/challenges/{cid}/board").status_code == 401


def test_copy_protection_and_stamp_are_present(app, client):
    _login(client)
    cid = _case_id(app)
    page = client.get(f"/challenge/{cid}").data.decode("utf-8")
    assert 'class="no-copy"' in page
    assert "addEventListener('copy'" in page or 'addEventListener(ev, function' in page
    assert "stampCaseClosed" in page

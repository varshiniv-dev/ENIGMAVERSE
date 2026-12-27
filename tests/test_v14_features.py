import json
from database import get_db
from services.scene_generator import build_scene
from services.puzzle_catalog import describe


def _login(client, user="agent_one", pw="Secret123"):
    client.post("/auth/login", data={"identifier": user, "password": pw})


def _room_id(app, title):
    with app.app_context():
        return get_db().execute("SELECT room_id FROM rooms WHERE title = ?", (title,)).fetchone()["room_id"]


def test_second_vault_is_locked_until_the_first_is_unsealed(app, client):
    _login(client)
    ledger = _room_id(app, "The Captain's Ledger")
    assert client.get("/vault").data.count(b"This vault is still sealed") == 1
    stage1 = client.get("/challenge/" + str(_first_stage(app, ledger)))
    assert stage1.status_code == 403
    refused = client.post(f"/api/vault/{ledger}/unlock", json={"code": "1837"})
    assert refused.status_code == 403


def _first_stage(app, room_id):
    with app.app_context():
        return get_db().execute("SELECT challenge_id FROM challenges WHERE room_id = ? ORDER BY stage_no LIMIT 1",
                                (room_id,)).fetchone()["challenge_id"]


def test_second_vault_opens_after_the_first_and_its_code_works(app, client):
    _login(client)
    lost = _room_id(app, "The Lost Pirate Vault")
    with app.app_context():
        db = get_db()
        stages = db.execute("SELECT challenge_id, title FROM challenges WHERE room_id = ? ORDER BY stage_no",
                            (lost,)).fetchall()
    answers = ["LOOK UNDER THE LIBRARY", "SEVEN", "2", "Chest Gamma"]
    for stg, ans in zip(stages, answers):
        assert client.post(f"/api/challenges/{stg['challenge_id']}/submit", json={"answer": ans}).get_json()["correct"]
    assert client.post(f"/api/vault/{lost}/unlock", json={"code": "4729"}).get_json()["correct"]

    ledger = _room_id(app, "The Captain's Ledger")
    assert b"This vault is still sealed" not in client.get("/vault").data
    with app.app_context():
        ledger_stages = get_db().execute("SELECT challenge_id, answer_hash, salt FROM challenges WHERE room_id = ? ORDER BY stage_no",
                                         (ledger,)).fetchall()
    assert len(ledger_stages) == 4
    for stg, ans in zip(ledger_stages, ["OPEN THE LEDGER BOOK", "64", "PIANO", "LEDGER"]):
        assert client.post(f"/api/challenges/{stg['challenge_id']}/submit", json={"answer": ans}).get_json()["correct"]
    code = client.post(f"/api/vault/{ledger}/unlock", json={"code": "1837"}).get_json()
    assert code["correct"] is True and code["xp_awarded"] == 400


def test_silly_cases_exist_and_are_solvable_by_the_same_rules(app, client):
    silly_seeds = [s for s in range(1, 60) if build_scene(s)["title"].startswith("The Case of the")]
    assert len(silly_seeds) >= 10
    for seed in silly_seeds[:3]:
        assert build_scene(seed)["answer"] in build_scene(seed)["suspects"]
    _login(client)
    page = client.get("/crime").data.decode("utf-8")
    assert "Enter scene" in page


def test_puzzle_tab_lists_every_type_and_type_pages_open(app, client):
    _login(client)
    tab = client.get("/puzzle-tab")
    assert tab.status_code == 200
    assert b"Caesar Cipher" in tab.data and b"Riddles" in tab.data
    assert client.get("/puzzle-tab/riddle").status_code == 200
    assert client.get("/puzzle-tab/no_such_type").status_code == 404
    assert describe("caesar_cipher")[0] == "Caesar Cipher"


def test_new_puzzle_families_are_seeded_with_their_full_size(app):
    with app.app_context():
        db = get_db()
        for key, expected in [("riddle", 16), ("binary", 12), ("morse", 12)]:
            n = db.execute("SELECT COUNT(*) AS c FROM challenges WHERE payload_json LIKE ?",
                           (f'%"series": "{key}"%',)).fetchone()["c"]
            assert n == expected, key


def test_new_families_unlock_one_trial_at_a_time(app, client):
    _login(client)
    with app.app_context():
        rows = get_db().execute("SELECT challenge_id, payload_json FROM challenges WHERE payload_json LIKE '%\"series\": \"binary\"%'").fetchall()
    trials = {json.loads(r["payload_json"])["order"]: r["challenge_id"] for r in rows}
    assert client.get(f"/challenge/{trials[2]}").status_code == 403
    assert client.get(f"/challenge/{trials[1]}").status_code == 200

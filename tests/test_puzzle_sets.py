from database import get_db
from services.puzzle_sets import puzzle_sequence


def _login(client):
    client.post("/auth/login", data={"identifier": "agent_one", "password": "Secret123"})


def _ids(app, sql, args=()):
    with app.app_context():
        return [r[0] for r in get_db().execute(sql, args).fetchall()]


def _uid(app):
    with app.app_context():
        return get_db().execute("SELECT user_id FROM users WHERE username = 'agent_one'").fetchone()["user_id"]


def test_a_puzzle_shows_every_puzzle_of_its_type(app):
    caesar = _ids(app, "SELECT challenge_id FROM challenges WHERE puzzle_type = 'caesar_cipher' AND room_id IS NULL ORDER BY challenge_id")
    with app.app_context():
        seq = puzzle_sequence(get_db(), _uid(app), caesar[0])
    assert seq is not None
    assert seq["total"] == len(caesar)
    assert seq["index"] == 0
    assert any("Cipher Chain" in it["title"] for it in seq["siblings"])


def test_solving_leads_to_the_next_puzzle_of_the_same_type(app, client):
    _login(client)
    caesar = _ids(app, "SELECT challenge_id FROM challenges WHERE puzzle_type = 'caesar_cipher' AND room_id IS NULL ORDER BY challenge_id")
    first = caesar[0]
    client.post(f"/api/challenges/{first}/submit", json={"answer": "THE CLICK IS AT MIDNIGHT"})
    page = client.get(f"/challenge/{first}").data.decode("utf-8")
    assert "NEXT PUZZLE" in page
    assert f"/challenge/{caesar[1]}" in page
    assert "NEXT_URL" in page


def test_the_end_of_a_set_points_to_explore_other_puzzles(app, client):
    _login(client)
    last = _ids(app, "SELECT challenge_id FROM challenges WHERE puzzle_type = 'mirror_writing' AND room_id IS NULL ORDER BY challenge_id")[-1]
    client.post(f"/api/challenges/{last}/submit", json={"answer": "FIND THE RING UNDER STATION"})
    page = client.get(f"/challenge/{last}").data.decode("utf-8")
    assert "END OF THIS SET" in page
    assert "Explore other puzzles" in page
    assert "/puzzle-tab" in page


def test_the_set_list_is_visible_on_a_puzzle_page(app, client):
    _login(client)
    first = _ids(app, "SELECT challenge_id FROM challenges WHERE puzzle_type = 'riddle' AND room_id IS NULL ORDER BY challenge_id")[0]
    page = client.get(f"/challenge/{first}").data.decode("utf-8")
    assert "More Riddles" in page


def test_vault_stages_do_not_show_a_puzzle_set(app, client):
    _login(client)
    lost = _ids(app, "SELECT room_id FROM rooms WHERE title = 'The Lost Pirate Vault'")[0]
    stage1 = _ids(app, "SELECT challenge_id FROM challenges WHERE room_id = ? ORDER BY stage_no LIMIT 1", (lost,))[0]
    page = client.get(f"/challenge/{stage1}").data.decode("utf-8")
    assert "More Caesar" not in page and "NEXT PUZZLE" not in page

from database import get_db
from services.scene_generator import build_scene
from services.scene_service import deduce, get_state, inspect, talk


def _login(client):
    client.post("/auth/login", data={"identifier": "agent_one", "password": "Secret123"})


def _user_id(app):
    with app.app_context():
        return get_db().execute("SELECT user_id FROM users WHERE username = 'agent_one'").fetchone()["user_id"]


def test_generator_is_deterministic():
    assert build_scene(7) == build_scene(7)
    assert build_scene(7) != build_scene(8)


def test_every_generated_case_is_solvable_by_playing_it(app):
    """Play each case through the real game rules: inspect everything, ask every
    question that unlocks, then accuse the culprit. Must succeed every time."""
    uid = _user_id(app)
    with app.app_context():
        db = get_db()
        for seed in range(1, 41):
            sid = f"gen{seed}"
            scene = build_scene(seed)
            for hs in scene["hotspots"]:
                ok, _ = inspect(db, uid, hs["id"], sid)
                assert ok, (seed, hs["id"])
            progressed = True
            while progressed:
                progressed = False
                for char_id, char in scene["characters"].items():
                    for opt in char["options"]:
                        already = get_state(db, uid, sid)["characters"][char_id]["options"]
                        if any(o["id"] == opt["id"] and o["asked"] for o in already):
                            continue
                        ok, _ = talk(db, uid, char_id, opt["id"], sid)
                        if ok:
                            progressed = True
            state = get_state(db, uid, sid)
            assert state["clue_count"] >= 3, (seed, state["clue_count"])
            wrong = next(s for s in scene["suspects"] if s != scene["answer"])
            ok, res = deduce(db, uid, wrong, sid)
            assert ok and res["correct"] is False, seed
            ok, res = deduce(db, uid, scene["answer"], sid)
            assert ok and res["correct"] is True, seed


def test_scene_api_rejects_unknown_scene_ids(client, app):
    _login(client)
    assert client.get("/api/scene/state?scene=gen9999999999").status_code == 400
    assert client.get("/api/scene/state?scene=nonsense").status_code == 400
    assert client.post("/api/scene/inspect", json={"scene": "gen0", "hotspot": "h0"}).status_code == 400


def test_crime_routes_and_choice_screen(client):
    _login(client)
    assert client.get("/play").status_code == 200
    assert client.get("/crime").status_code == 200
    assert client.get("/play/puzzles").status_code == 200
    assert client.get("/crime/12345").status_code == 200
    assert client.get("/crime/0").status_code == 404


def test_login_lands_on_choice_screen(client):
    resp = client.post("/auth/login", data={"identifier": "agent_one", "password": "Secret123"})
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/play")


def test_generated_scene_progress_is_separate_from_snowfall(app, client):
    _login(client)
    client.post("/api/scene/inspect", json={"scene": "gen77", "hotspot": "h0"})
    assert client.get("/api/scene/state?scene=gen77").get_json()["inspected_count"] == 1
    assert client.get("/api/scene/state?scene=himalayan").get_json()["inspected_count"] == 0


def test_solved_puzzle_offers_a_lead_into_crime(app, client):
    _login(client)
    with app.app_context():
        db = get_db()
        cid = db.execute(
            """SELECT ch.challenge_id FROM challenges ch JOIN categories c ON c.category_id = ch.category_id
               WHERE c.category_name = 'Puzzle Dimension' AND ch.room_id IS NULL
               AND ch.puzzle_type != 'detective_case' LIMIT 1""").fetchone()[0]
        db.execute(
            """INSERT INTO progress (user_id, challenge_id, status, completed_at, score_awarded)
               SELECT user_id, ?, 'completed', datetime('now'), 10 FROM users WHERE username='agent_one'
               ON CONFLICT(user_id, challenge_id) DO UPDATE SET status='completed'""", (cid,))
        db.commit()
    page = client.get(f"/challenge/{cid}")
    assert b"Follow the lead to a crime scene" in page.data

import json
from database import get_db
from services.doc_highlights import highlight_html


def _login(client, user="agent_one", pw="Secret123"):
    client.post("/auth/login", data={"identifier": user, "password": pw})


def _case(app, part):
    with app.app_context():
        r = get_db().execute("SELECT challenge_id, answer_hash, salt, payload_json FROM challenges WHERE title LIKE ?",
                             (f"%{part}%",)).fetchone()
        return r["challenge_id"], json.loads(r["payload_json"])


def test_highlight_wraps_matching_text_and_escapes_everything_else():
    out = str(highlight_html("Ruby <b>Stone</b> signed out the key", ["Ruby <b>Stone</b>"]))
    assert '<mark class="doc-mark"' in out
    assert "&lt;b&gt;" in out and "<b>" not in out
    assert str(highlight_html("plain text", [])) == "plain text"


def test_player_can_highlight_a_real_phrase_and_it_comes_back(app, client):
    _login(client)
    cid, payload = _case(app, "Stolen Golden Trophy")
    phrase = "spare cabinet key signed out"
    doc = next(e for e in payload["evidence"] if e["id"] == "EV-501")
    assert phrase.lower() in doc["content"].lower() or "Spare cabinet key signed out" in doc["content"]
    real = "Spare cabinet key signed out by R. Stone"
    assert real in doc["content"]
    ok = client.post(f"/api/challenges/{cid}/highlights/add", json={"evidence": "EV-501", "phrase": real})
    assert ok.status_code == 200
    page = client.get(f"/challenge/{cid}").data.decode("utf-8")
    assert "<mark class=\"doc-mark\"" in page and "Spare cabinet key signed out by R. Stone" in page


def test_highlights_must_come_from_the_document(app, client):
    _login(client)
    cid, _ = _case(app, "Stolen Golden Trophy")
    bad = client.post(f"/api/challenges/{cid}/highlights/add", json={"evidence": "EV-501", "phrase": "not in the document at all"})
    assert bad.status_code == 400
    wrong_doc = client.post(f"/api/challenges/{cid}/highlights/add", json={"evidence": "EV-999", "phrase": "anything here"})
    assert wrong_doc.status_code == 400


def test_highlight_can_be_removed(app, client):
    _login(client)
    cid, _ = _case(app, "Stolen Golden Trophy")
    real = "Spare cabinet key signed out by R. Stone"
    client.post(f"/api/challenges/{cid}/highlights/add", json={"evidence": "EV-501", "phrase": real})
    client.post(f"/api/challenges/{cid}/highlights/remove", json={"evidence": "EV-501", "phrase": real})
    assert "<mark class=\"doc-mark\"" not in client.get(f"/challenge/{cid}").data.decode("utf-8")


def test_scene_hints_unlock_one_at_a_time_and_are_remembered(app, client):
    _login(client)
    assert client.get("/api/scene/state?scene=himalayan").get_json()["hints_revealed"] == []
    first = client.post("/api/scene/hint", json={"scene": "himalayan"}).get_json()
    assert first["number"] == 1 and first["total"] == 3
    client.post("/api/scene/hint", json={"scene": "himalayan"})
    client.post("/api/scene/hint", json={"scene": "himalayan"})
    state = client.get("/api/scene/state?scene=himalayan").get_json()
    assert len(state["hints_revealed"]) == 3
    assert client.post("/api/scene/hint", json={"scene": "himalayan"}).status_code == 400


def test_generated_scenes_have_three_hints(app, client):
    from services.scene_generator import build_scene
    assert len(build_scene(42)["hints"]) == 3
    _login(client)
    got = client.post("/api/scene/hint", json={"scene": "gen42"}).get_json()
    assert got["hint"] == build_scene(42)["hints"][0]


def test_the_three_new_cases_can_be_solved_with_their_answers(app, client):
    _login(client)
    answers = {
        "Stolen Golden Trophy": {"suspect": "stone", "evidence": ["EV-501", "EV-502"]},
        "Ice Cream Getaway": {"suspect": "gary", "evidence": ["EV-604", "EV-606"]},
        "Missing Robot Dog": {"suspect": "nora", "evidence": ["EV-701", "EV-705"]},
    }
    for part, answer in answers.items():
        cid, _ = _case(app, part)
        res = client.post(f"/api/challenges/{cid}/submit", json={"answer": json.dumps(answer)}).get_json()
        assert res["correct"] is True, part
        assert res["xp_awarded"] > 0
    cid, _ = _case(app, "Stolen Golden Trophy")
    page = client.get(f"/challenge/{cid}").data.decode("utf-8")
    assert "CASE-INV-005" in page and "photo" in page.lower()

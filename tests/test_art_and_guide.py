from services.art import evidence_image_url, photo_art, portrait_svg


def _login(client):
    client.post("/auth/login", data={"identifier": "agent_one", "password": "Secret123"})


def test_portraits_are_the_same_every_time_and_differ_between_people():
    assert str(portrait_svg("Ruby Stone")) == str(portrait_svg("Ruby Stone"))
    variety = {str(portrait_svg(n)) for n in ["Ruby Stone", "Gary Bloom", "Nora Pike", "Tomas Greaves", "Ada Quinn"]}
    assert len(variety) >= 4


def test_portrait_and_photo_are_valid_svg_and_escape_text():
    assert str(portrait_svg("Anyone")).startswith("<svg")
    out = str(photo_art("EV-1", '<script>alert(1)</script>'))
    assert "<script>" not in out and "&lt;script&gt;" in out


def test_no_real_picture_means_the_drawn_one_is_used():
    assert evidence_image_url("EV-DOES-NOT-EXIST") is None


def test_the_guide_ships_on_every_page_and_the_case_page_has_art(app, client):
    _login(client)
    dash = client.get("/dashboard").data.decode("utf-8")
    assert 'id="inspectorWalker"' in dash and "inspector.js" in dash
    from database import get_db
    with app.app_context():
        cid = get_db().execute("SELECT challenge_id FROM challenges WHERE title LIKE '%Stolen Golden Trophy%'").fetchone()[0]
    case = client.get(f"/challenge/{cid}").data.decode("utf-8")
    assert "suspect-portrait" in case
    assert 'aria-label="Portrait"' in case
    assert "ev-photo" in case and "paper" not in case.lower() or "evidence-card-draggable" in case
    assert "CASE-INV-005" in case

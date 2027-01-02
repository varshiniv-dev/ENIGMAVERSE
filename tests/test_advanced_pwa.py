import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _login(client):
    client.post("/auth/login", data={"identifier": "agent_one", "password": "Secret123"})


def _manifest(client):
    return client.get("/manifest.json").get_json(force=True)


def test_manifest_declares_every_advanced_feature(client):
    m = _manifest(client)
    assert m["shortcuts"]
    assert m["file_handlers"][0]["action"] == "/clue-file"
    assert m["launch_handler"]["client_mode"] == "focus-existing"
    assert m["protocol_handlers"][0]["protocol"] == "web+enigma"
    assert m["share_target"]["action"] == "/share-target"
    assert m["widgets"][0]["data"] == "/api/widget/daily"
    assert "window-controls-overlay" in m["display_override"]
    assert "tabbed" in m["display_override"]
    assert m["edge_side_panel"]["preferred_width"] >= 300
    assert "side_panel" not in m and "tabbed" not in m


def test_the_widget_card_file_exists_and_is_valid(client):
    card = json.load(open(os.path.join(ROOT, "static", "widgets", "daily-card.json"), encoding="utf-8"))
    assert card["type"] == "AdaptiveCard"


def test_widget_data_is_public_and_has_no_personal_data(client):
    data = client.get("/api/widget/daily").get_json()
    assert set(data) == {"title", "detail"}
    assert data["title"]


def test_protocol_links_open_the_right_pages(client):
    assert client.get("/open?link=web%2Benigma%3Avault").headers["Location"].endswith("/vault")
    assert client.get("/open?link=web%2Benigma%3Apuzzles").headers["Location"].endswith("/puzzle-tab")
    assert client.get("/open?link=web%2Benigma%3Aomega").headers["Location"].endswith("/omega")
    assert client.get("/open?link=web%2Benigma%3Acase%2F12").headers["Location"].endswith("/challenge/12")


def test_unknown_protocol_links_never_leave_the_site(client):
    loc = client.get("/open?link=https%3A%2F%2Fevil.example").headers["Location"]
    assert loc.endswith("/dashboard") and "evil" not in loc
    loc = client.get("/open?link=web%2Benigma%3Anonsense").headers["Location"]
    assert loc.endswith("/dashboard")


def test_share_target_shows_text_and_escapes_it(client):
    page = client.get("/share-target?title=Lead&text=%3Cscript%3Ealert(1)%3C%2Fscript%3E&url=https%3A%2F%2Fexample.org").data.decode("utf-8")
    assert "<script>alert(1)</script>" not in page
    assert "&lt;script&gt;" in page
    assert "Nothing is saved yet" in page


def test_clue_file_page_loads_and_reads_on_device(client):
    page = client.get("/clue-file").data.decode("utf-8")
    assert 'id="clueInput"' in page and "launchQueue" in page
    assert "FileReader" in page


def test_offline_page_still_works(client):
    assert client.get("/offline").status_code == 200


def test_window_controls_script_is_loaded(client):
    _login(client)
    page = client.get("/dashboard").data.decode("utf-8")
    assert "window-controls.js" in page

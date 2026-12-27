"""Visits every page of the site as a player and as an admin, and fails on any server error."""
import re
from database import get_db

PARAM_VALUES = {"challenge_id": "1", "room_id": "1", "prog_id": "1", "slug": "", "reflection_id": "1",
                "seed": "12345", "scene_id": "x", "suspect": "x"}


def _sample_url(app, rule):
    url = rule.rule
    for arg in rule.arguments:
        if arg == "slug":
            with app.app_context():
                row = get_db().execute("SELECT slug FROM programming_challenges LIMIT 1").fetchone()
                value = row["slug"] if row else "x"
        else:
            value = PARAM_VALUES.get(arg, "1")
        url = re.sub(rf"<(?:\w+:)?{arg}>", value, url)
    return url


def _login(client, user, pw):
    client.post("/auth/login", data={"identifier": user, "password": pw})


def _get_pages(app):
    skip = ("/auth/logout", "/profile", "/static", "/admin/users")  # logout/delete handled separately
    pages = []
    for rule in app.url_map.iter_rules():
        if "GET" not in rule.methods or rule.endpoint == "static":
            continue
        url = _sample_url(app, rule)
        if any(url.startswith(s) for s in skip) or "<" in url:
            continue
        pages.append(url)
    return sorted(set(pages))


def test_every_player_page_loads_without_server_error(app, client):
    _login(client, "agent_one", "Secret123")
    failures = []
    for url in _get_pages(app):
        if url.startswith("/admin"):
            continue
        res = client.get(url)
        if res.status_code >= 500 or b"Traceback" in res.data:
            failures.append((url, res.status_code))
    assert failures == [], f"Server errors on: {failures}"


def test_every_admin_page_loads_without_server_error(app, client):
    _login(client, "admin_boss", "AdminPass123")
    failures = []
    for url in _get_pages(app):
        if not url.startswith("/admin"):
            continue
        res = client.get(url)
        if res.status_code >= 500 or b"Traceback" in res.data:
            failures.append((url, res.status_code))
    assert failures == [], f"Server errors on: {failures}"


def test_public_pages_load(client):
    for url in ["/", "/auth/login", "/auth/register", "/offline", "/version"]:
        assert client.get(url).status_code == 200, url

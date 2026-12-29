def _login(client):
    client.post("/auth/login", data={"identifier": "agent_one", "password": "Secret123"})


def test_dashboard_has_the_bureau_key_and_every_section(client):
    _login(client)
    page = client.get("/dashboard").data.decode("utf-8")
    assert 'id="bureauKey"' in page and 'id="bureauMenu"' in page
    for href in ["/investigations", "/puzzle-tab", "/series", "/vault", "/achievements",
                 "/leaderboard", "/journal", "/certificate", "/settings", "/crime"]:
        assert href in page, href
    assert page.count('class="bureau-tile"') >= 20


def test_director_console_only_appears_for_admins(client):
    _login(client)
    assert "Director Console" not in client.get("/dashboard").data.decode("utf-8")
    client.get("/auth/logout")
    client.post("/auth/login", data={"identifier": "admin_boss", "password": "AdminPass123"})
    assert "Director Console" in client.get("/dashboard").data.decode("utf-8")

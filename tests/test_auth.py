def test_registration_and_duplicates(client):
    res = client.post(
        "/auth/register",
        data={
            "full_name": "Nova Sterling",
            "username": "nova_s",
            "email": "nova@enigma.local",
            "password": "Password9",
            "confirm_password": "Password9",
        },
        follow_redirects=True,
    )
    assert res.status_code == 200
    assert b"Investigator credentials issued" in res.data

    # Duplicate email
    dup_email = client.post(
        "/auth/register",
        data={
            "full_name": "Nova Two",
            "username": "nova_two",
            "email": "nova@enigma.local",
            "password": "Password9",
            "confirm_password": "Password9",
        },
    )
    assert dup_email.status_code == 400
    assert b"already exists" in dup_email.data

    # Duplicate username
    dup_user = client.post(
        "/auth/register",
        data={
            "full_name": "Nova Three",
            "username": "nova_s",
            "email": "nova3@enigma.local",
            "password": "Password9",
            "confirm_password": "Password9",
        },
    )
    assert dup_user.status_code == 400
    assert b"already taken" in dup_user.data


def test_login_logout_and_route_protection(client):
    # Unauthenticated redirect
    unauth = client.get("/dashboard")
    assert unauth.status_code == 302

    # Wrong password
    bad = client.post(
        "/auth/login", data={"identifier": "agent_one", "password": "WrongPassword1"})
    assert bad.status_code == 401

    # Valid login
    good = client.post(
        "/auth/login",
        data={"identifier": "agent_one", "password": "Secret123"},
        follow_redirects=True,
    )
    assert good.status_code == 200
    assert b"agent_one" in good.data

    # Logout
    out = client.get("/auth/logout", follow_redirects=True)
    assert out.status_code == 200
    assert client.get("/dashboard").status_code == 302

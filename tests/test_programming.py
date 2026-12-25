from database import get_db


def test_programming_sandbox_security_and_xp_award(app, client):
    client.post("/auth/login", data={"identifier": "agent_one", "password": "Secret123"})

    with app.app_context():
        db = get_db()
        trial = db.execute(
            "SELECT prog_challenge_id, base_xp FROM programming_challenges WHERE slug = 'caesar-frequency-decrypt'"
        ).fetchone()
        pid = trial["prog_challenge_id"]
        expected_xp = trial["base_xp"]
        xp_before = db.execute(
            "SELECT total_xp FROM users WHERE username = 'agent_one'"
        ).fetchone()["total_xp"]

    # 1. Malicious import must be blocked by AST policy
    malicious = client.post(
        f"/api/programming/{pid}/run",
        json={"code": "import os\ndef decode_shift(t, s): return os.getcwd()"},
    )
    mal_data = malicious.get_json()
    assert mal_data["ok"] is False
    assert "security policy" in mal_data["error"].lower()

    # 2. Valid solution passes all visible & hidden test cases and awards XP once
    valid_code = (
        "def decode_shift(text: str, shift: int) -> str:\n"
        "    out = []\n"
        "    for ch in text:\n"
        "        if 'A' <= ch <= 'Z':\n"
        "            out.append(chr((ord(ch) - 65 - shift) % 26 + 65))\n"
        "        else:\n"
        "            out.append(ch)\n"
        "    return ''.join(out)\n"
    )
    solved = client.post(f"/api/programming/{pid}/run", json={"code": valid_code})
    solved_data = solved.get_json()
    assert solved_data["ok"] is True
    assert solved_data["all_passed"] is True
    assert solved_data["xp_awarded"] == expected_xp
    assert solved_data["total_xp"] == xp_before + expected_xp

    # 3. Re-submitting same solution must not double-award XP
    resubmit = client.post(f"/api/programming/{pid}/run", json={"code": valid_code})
    assert resubmit.get_json()["xp_awarded"] == 0

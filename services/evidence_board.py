"""Evidence board: pins and string links that each player arranges per case.

Only evidence IDs that exist in the case file are accepted, so the board can
never store anything outside the case."""
import json
import sqlite3


def _case_evidence_ids(conn: sqlite3.Connection, challenge_id: int) -> set | None:
    row = conn.execute(
        "SELECT payload_json FROM challenges WHERE challenge_id = ? AND is_active = 1",
        (challenge_id,),
    ).fetchone()
    if row is None:
        return None
    payload = json.loads(row["payload_json"])
    return {e["id"] for e in payload.get("evidence", [])}


def get_board(conn, user_id: int, challenge_id: int) -> dict:
    pins = [
        r["evidence_id"]
        for r in conn.execute(
            "SELECT evidence_id FROM board_items WHERE user_id = ? AND challenge_id = ? ORDER BY evidence_id",
            (user_id, challenge_id),
        ).fetchall()
    ]
    links = [
        [r["a"], r["b"]]
        for r in conn.execute(
            "SELECT a, b FROM board_links WHERE user_id = ? AND challenge_id = ? ORDER BY a, b",
            (user_id, challenge_id),
        ).fetchall()
    ]
    return {"pins": pins, "links": links}


def set_pin(conn, user_id: int, challenge_id: int, evidence_id: str, pinned: bool):
    valid = _case_evidence_ids(conn, challenge_id)
    if valid is None:
        return False, {"error": "Case file not found."}
    if evidence_id not in valid:
        return False, {"error": "That evidence is not part of this case."}
    if pinned:
        conn.execute(
            "INSERT OR IGNORE INTO board_items (user_id, challenge_id, evidence_id) VALUES (?, ?, ?)",
            (user_id, challenge_id, evidence_id),
        )
    else:
        conn.execute(
            "DELETE FROM board_items WHERE user_id = ? AND challenge_id = ? AND evidence_id = ?",
            (user_id, challenge_id, evidence_id),
        )
        conn.execute(
            "DELETE FROM board_links WHERE user_id = ? AND challenge_id = ? AND (a = ? OR b = ?)",
            (user_id, challenge_id, evidence_id, evidence_id),
        )
    conn.commit()
    return True, get_board(conn, user_id, challenge_id)


def add_link(conn, user_id: int, challenge_id: int, a: str, b: str):
    valid = _case_evidence_ids(conn, challenge_id)
    if valid is None:
        return False, {"error": "Case file not found."}
    if a == b or a not in valid or b not in valid:
        return False, {"error": "Choose two different pieces of evidence from this case."}
    first, second = sorted([a, b])
    for ev in (first, second):
        conn.execute(
            "INSERT OR IGNORE INTO board_items (user_id, challenge_id, evidence_id) VALUES (?, ?, ?)",
            (user_id, challenge_id, ev),
        )
    conn.execute(
        "INSERT OR IGNORE INTO board_links (user_id, challenge_id, a, b) VALUES (?, ?, ?, ?)",
        (user_id, challenge_id, first, second),
    )
    conn.commit()
    return True, get_board(conn, user_id, challenge_id)


def remove_link(conn, user_id: int, challenge_id: int, a: str, b: str):
    first, second = sorted([a, b])
    conn.execute(
        "DELETE FROM board_links WHERE user_id = ? AND challenge_id = ? AND a = ? AND b = ?",
        (user_id, challenge_id, first, second),
    )
    conn.commit()
    return True, get_board(conn, user_id, challenge_id)


def clear_board(conn, user_id: int, challenge_id: int):
    conn.execute("DELETE FROM board_links WHERE user_id = ? AND challenge_id = ?", (user_id, challenge_id))
    conn.execute("DELETE FROM board_items WHERE user_id = ? AND challenge_id = ?", (user_id, challenge_id))
    conn.commit()
    return True, get_board(conn, user_id, challenge_id)

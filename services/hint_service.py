import sqlite3
from services.auth_service import log_activity


def request_next_hint(
    conn: sqlite3.Connection, user_id: int, challenge_id: int
) -> tuple[bool, dict]:
    challenge = conn.execute(
        "SELECT challenge_id, title, base_xp, is_active FROM challenges WHERE challenge_id = ?",
        (challenge_id,),
    ).fetchone()
    if not challenge or not challenge["is_active"]:
        return False, {"error": "Challenge is unavailable."}

    # Ensure progress record exists
    conn.execute(
        """
        INSERT OR IGNORE INTO progress (user_id, challenge_id, status)
        VALUES (?, ?, 'in_progress')
        """,
        (user_id, challenge_id),
    )
    prog = conn.execute(
        "SELECT progress_id, status, hints_used FROM progress WHERE user_id = ? AND challenge_id = ?",
        (user_id, challenge_id),
    ).fetchone()

    current_used = prog["hints_used"]
    if current_used >= 3:
        # Return already unlocked hints without charging again
        unlocked = conn.execute(
            """
            SELECT hint_order, hint_text FROM hints
            WHERE challenge_id = ? AND hint_order <= ?
            ORDER BY hint_order ASC
            """,
            (challenge_id, current_used),
        ).fetchall()
        return False, {
            "error": "All 3 intelligence hints have already been decrypted.",
            "hints": [dict(h) for h in unlocked],
            "hints_used": current_used,
        }

    next_order = current_used + 1
    hint_row = conn.execute(
        """
        SELECT hint_order, hint_text FROM hints
        WHERE challenge_id = ? AND hint_order = ?
        """,
        (challenge_id, next_order),
    ).fetchone()

    if not hint_row:
        return False, {"error": "No further hints configured for this file."}

    if prog["status"] != "completed":
        conn.execute(
            "UPDATE progress SET hints_used = ? WHERE progress_id = ?",
            (next_order, prog["progress_id"]),
        )
        log_activity(
            conn,
            user_id,
            f"Decrypted Hint #{next_order} on '{challenge['title']}'",
        )
        conn.commit()

    all_unlocked = conn.execute(
        """
        SELECT hint_order, hint_text FROM hints
        WHERE challenge_id = ? AND hint_order <= ?
        ORDER BY hint_order ASC
        """,
        (challenge_id, next_order),
    ).fetchall()

    xp_penalty_per_hint = int(round(challenge["base_xp"] * 0.15))
    return True, {
        "hint": dict(hint_row),
        "hints": [dict(h) for h in all_unlocked],
        "hints_used": next_order,
        "xp_penalty_total": xp_penalty_per_hint * next_order,
    }

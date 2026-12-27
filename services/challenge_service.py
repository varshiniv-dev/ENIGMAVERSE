from datetime import datetime, timezone
import json
import sqlite3
from services.achievement_service import evaluate_achievements
from services.auth_service import log_activity
from services.reflection_service import get_reflection_for_challenge
from services.scoring_service import calculate_level, calculate_score
from services.validation_service import verify_answer


# A vault that can only be opened after another vault has been unsealed.
ROOM_PREREQUISITES = {"The Captain's Ledger": "The Lost Pirate Vault"}


def room_unlocked(conn: sqlite3.Connection, user_id: int, room_id: int) -> bool:
    title = conn.execute("SELECT title FROM rooms WHERE room_id = ?", (room_id,)).fetchone()
    if title is None:
        return False
    prereq = ROOM_PREREQUISITES.get(title["title"])
    if prereq is None:
        return True
    done = conn.execute(
        """
        SELECT 1 FROM room_completions rc
        JOIN rooms r ON r.room_id = rc.room_id
        WHERE rc.user_id = ? AND r.title = ?
        """,
        (user_id, prereq),
    ).fetchone()
    return done is not None


def is_challenge_unlocked(
    conn: sqlite3.Connection, user_id: int, challenge_row: sqlite3.Row
) -> bool:
    """
    Standalone challenges (room_id IS NULL) are unlocked by default.
    A vault needs its prerequisite vault unsealed first, and its stages open in order.
    """
    room_id = challenge_row["room_id"]
    stage_no = challenge_row["stage_no"] or 0
    if room_id is None:
        return True
    if not room_unlocked(conn, user_id, room_id):
        return False
    if stage_no <= 1:
        return True

    prev_stage = conn.execute(
        """
        SELECT ch.challenge_id FROM challenges ch
        JOIN progress p ON ch.challenge_id = p.challenge_id
        WHERE ch.room_id = ? AND ch.stage_no = ? AND p.user_id = ? AND p.status = 'completed'
        """,
        (room_id, stage_no - 1, user_id),
    ).fetchone()
    return prev_stage is not None


def start_or_get_progress(
    conn: sqlite3.Connection, user_id: int, challenge_id: int
) -> dict:
    conn.execute(
        """
        INSERT OR IGNORE INTO progress (user_id, challenge_id, status, started_at)
        VALUES (?, ?, 'in_progress', datetime('now'))
        """,
        (user_id, challenge_id),
    )
    conn.commit()
    row = conn.execute(
        "SELECT * FROM progress WHERE user_id = ? AND challenge_id = ?",
        (user_id, challenge_id),
    ).fetchone()
    return dict(row)


def get_safe_challenge_payload(challenge_row: sqlite3.Row) -> dict:
    """Returns challenge metadata strictly WITHOUT answer_hash, salt, or alias_hashes."""
    payload = json.loads(challenge_row["payload_json"])
    # Vault digits are only revealed server-side after a correct solve.
    payload.pop("vault_digit", None)
    payload.pop("stage_note", None)
    return {
        "challenge_id": challenge_row["challenge_id"],
        "category_id": challenge_row["category_id"],
        "room_id": challenge_row["room_id"],
        "title": challenge_row["title"],
        "description": challenge_row["description"],
        "difficulty": challenge_row["difficulty"],
        "puzzle_type": challenge_row["puzzle_type"],
        "payload": payload,
        "base_xp": challenge_row["base_xp"],
        "time_limit_sec": challenge_row["time_limit_sec"],
        "stage_no": challenge_row["stage_no"],
    }


def submit_challenge_answer(
    conn: sqlite3.Connection, user_id: int, challenge_id: int, submitted_answer: str
) -> tuple[int, dict]:
    """
    Validates a player's submission server-side.
    Returns (http_status_code, response_dict).
    """
    challenge = conn.execute(
        "SELECT * FROM challenges WHERE challenge_id = ?", (challenge_id,)
    ).fetchone()
    if not challenge or not challenge["is_active"]:
        return 404, {"ok": False, "error": "Case file not found or archived."}

    if not is_challenge_unlocked(conn, user_id, challenge):
        return 403, {
            "ok": False,
            "error": "This stage is sealed. Complete the preceding vault stage first.",
        }
    from services.puzzle_series import series_unlocked
    if not series_unlocked(conn, user_id, challenge):
        return 403, {
            "ok": False,
            "error": "Solve the previous trial in this series first.",
        }

    prog = start_or_get_progress(conn, user_id, challenge_id)
    if prog["status"] == "completed":
        return 409, {
            "ok": False,
            "already_completed": True,
            "error": "Case already solved. XP has already been credited to your dossier.",
        }

    # Server-side timer verification
    elapsed_sec = 0.0
    if prog["started_at"]:
        try:
            started_dt = datetime.strptime(
                prog["started_at"], "%Y-%m-%d %H:%M:%S"
            )
            elapsed_sec = max(
                0.0, (datetime.now(timezone.utc).replace(tzinfo=None) - started_dt).total_seconds()
            )
        except ValueError:
            elapsed_sec = 0.0

    time_limit = challenge["time_limit_sec"] or 0
    if time_limit > 0 and elapsed_sec > time_limit:
        conn.execute(
            "UPDATE progress SET started_at = datetime('now'), attempts = attempts + 1 WHERE progress_id = ?",
            (prog["progress_id"],),
        )
        conn.execute(
            """
            INSERT INTO attempts (user_id, challenge_id, submitted_answer, is_correct)
            VALUES (?, ?, ?, 0)
            """,
            (user_id, challenge_id, "[TIME_EXPIRED]"),
        )
        conn.commit()
        return 400, {
            "ok": False,
            "timed_out": True,
            "error": f"Time limit ({time_limit}s) expired! Clock has been reset for a fresh attempt.",
        }

    is_correct = verify_answer(
        submitted_answer=submitted_answer,
        stored_hash=challenge["answer_hash"],
        salt=challenge["salt"],
        alias_hashes_json=challenge["alias_hashes_json"],
        case_sensitive=bool(challenge["case_sensitive"]),
    )

    safe_logged_answer = str(submitted_answer)[:300]
    conn.execute(
        """
        INSERT INTO attempts (user_id, challenge_id, submitted_answer, is_correct)
        VALUES (?, ?, ?, ?)
        """,
        (user_id, challenge_id, safe_logged_answer, 1 if is_correct else 0),
    )

    if not is_correct:
        new_attempts = prog["attempts"] + 1
        conn.execute(
            "UPDATE progress SET attempts = ? WHERE progress_id = ?",
            (new_attempts, prog["progress_id"]),
        )
        conn.commit()
        return 200, {
            "ok": True,
            "correct": False,
            "attempts": new_attempts,
            "message": "Verification failed. The evidence does not match this conclusion.",
        }

    # Correct answer: compute score, mark completed, award XP once
    wrong_attempts = prog["attempts"]
    total_attempts = wrong_attempts + 1
    hints_used = prog["hints_used"]
    awarded_xp = calculate_score(
        base_xp=challenge["base_xp"],
        hints_used=hints_used,
        wrong_attempts=wrong_attempts,
        elapsed_sec=elapsed_sec,
        time_limit_sec=time_limit,
    )
    completed_fast = time_limit > 0 and elapsed_sec <= (time_limit / 2.0)

    user_before = conn.execute(
        "SELECT total_xp FROM users WHERE user_id = ?", (user_id,)
    ).fetchone()["total_xp"]
    old_level = calculate_level(user_before)

    conn.execute(
        """
        UPDATE progress
        SET status = 'completed',
            completed_at = datetime('now'),
            attempts = ?,
            score_awarded = ?
        WHERE progress_id = ?
        """,
        (total_attempts, awarded_xp, prog["progress_id"]),
    )
    conn.execute(
        "UPDATE users SET total_xp = total_xp + ? WHERE user_id = ?",
        (awarded_xp, user_id),
    )
    log_activity(
        conn,
        user_id,
        f"Solved '{challenge['title']}' (+{awarded_xp} XP)",
    )

    new_total_xp = user_before + awarded_xp
    new_level = calculate_level(new_total_xp)

    unlocked_badges = evaluate_achievements(
        conn,
        user_id,
        just_completed_challenge=dict(challenge),
        hints_used_on_challenge=hints_used,
        completed_fast=completed_fast,
    )
    already_reflected = (
        get_reflection_for_challenge(conn, user_id, challenge_id) is not None
    )
    conn.commit()

    payload = json.loads(challenge["payload_json"])
    vault_digit = payload.get("vault_digit")

    return 200, {
        "ok": True,
        "correct": True,
        "challenge_id": challenge_id,
        "challenge_title": challenge["title"],
        "xp_awarded": awarded_xp,
        "time_taken_sec": int(round(elapsed_sec)),
        "attempts": total_attempts,
        "hints_used": hints_used,
        "total_xp": new_total_xp,
        "level": new_level,
        "leveled_up": new_level > old_level,
        "vault_digit": vault_digit,
        "unlocked_achievements": unlocked_badges,
        "already_reflected": already_reflected,
        "message": f"Authenticated! +{awarded_xp} XP credited to your dossier.",
    }


def submit_vault_master_code(
    conn: sqlite3.Connection, user_id: int, room_id: int, submitted_code: str
) -> tuple[int, dict]:
    room = conn.execute(
        "SELECT * FROM rooms WHERE room_id = ? AND is_active = 1", (room_id,)
    ).fetchone()
    if not room:
        return 404, {"ok": False, "error": "Escape vault not found."}
    if not room_unlocked(conn, user_id, room_id):
        return 403, {"ok": False, "error": "This vault is still sealed. Unseal the vault before it first."}

    stages = conn.execute(
        """
        SELECT ch.challenge_id, ch.stage_no, p.status, p.attempts, p.started_at, p.completed_at
        FROM challenges ch
        LEFT JOIN progress p ON ch.challenge_id = p.challenge_id AND p.user_id = ?
        WHERE ch.room_id = ? AND ch.is_active = 1
        ORDER BY ch.stage_no ASC
        """,
        (user_id, room_id),
    ).fetchall()

    if not stages or any(s["status"] != "completed" for s in stages):
        return 403, {
            "ok": False,
            "error": "All 4 vault stages must be solved before unlocking the master mechanism.",
        }

    already_escaped = conn.execute(
        "SELECT * FROM room_completions WHERE user_id = ? AND room_id = ?",
        (user_id, room_id),
    ).fetchone()
    if already_escaped:
        return 409, {
            "ok": False,
            "already_completed": True,
            "error": "You have already unsealed this vault.",
        }

    if not verify_answer(submitted_code, room["final_code_hash"], room["final_code_salt"]):
        return 200, {
            "ok": True,
            "correct": False,
            "message": "Invalid master cipher sequence. The vault bolts remain locked.",
        }

    total_attempts = sum((s["attempts"] or 1) for s in stages)
    bonus_xp = room["bonus_xp"]

    conn.execute(
        """
        INSERT INTO room_completions (user_id, room_id, total_time_sec, total_attempts, bonus_awarded)
        VALUES (?, ?, ?, ?, ?)
        """,
        (user_id, room_id, 0, total_attempts, bonus_xp),
    )
    conn.execute(
        "UPDATE users SET total_xp = total_xp + ? WHERE user_id = ?",
        (bonus_xp, user_id),
    )
    log_activity(
        conn, user_id, f"Unsealed Secret Vault: {room['title']} (+{bonus_xp} XP)"
    )
    unlocked_badges = evaluate_achievements(conn, user_id)
    conn.commit()

    user_row = conn.execute(
        "SELECT total_xp FROM users WHERE user_id = ?", (user_id,)
    ).fetchone()

    return 200, {
        "ok": True,
        "correct": True,
        "xp_awarded": bonus_xp,
        "total_xp": user_row["total_xp"],
        "level": calculate_level(user_row["total_xp"]),
        "unlocked_achievements": unlocked_badges,
        "message": f"VAULT UNSEALED! +{bonus_xp} XP Master Vault Bonus awarded.",
    }

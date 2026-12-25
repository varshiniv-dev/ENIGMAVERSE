import sqlite3
from services.auth_service import log_activity


def evaluate_achievements(
    conn: sqlite3.Connection,
    user_id: int,
    just_completed_challenge: dict | None = None,
    hints_used_on_challenge: int = 0,
    completed_fast: bool = False,
) -> list[dict]:
    """
    Checks all achievement criteria for user_id and awards newly earned badges.
    Returns list of newly unlocked achievement dicts.
    """
    existing_ids = {
        row["achievement_id"]
        for row in conn.execute(
            "SELECT achievement_id FROM user_achievements WHERE user_id = ?", (
                user_id,)
        ).fetchall()
    }

    all_achievements = conn.execute("SELECT * FROM achievements").fetchall()

    # Gather player stats
    total_completed = conn.execute(
        "SELECT COUNT(*) AS c FROM progress WHERE user_id = ? AND status = 'completed'",
        (user_id,),
    ).fetchone()["c"]

    investigation_completed = conn.execute(
        """
        SELECT COUNT(*) AS c FROM progress p
        JOIN challenges ch ON p.challenge_id = ch.challenge_id
        JOIN categories cat ON ch.category_id = cat.category_id
        WHERE p.user_id = ? AND p.status = 'completed'
          AND cat.category_name = 'Investigation Mode'
        """,
        (user_id,),
    ).fetchone()["c"]

    cipher_completed = conn.execute(
        """
        SELECT COUNT(*) AS c FROM progress p
        JOIN challenges ch ON p.challenge_id = ch.challenge_id
        WHERE p.user_id = ? AND p.status = 'completed'
          AND ch.puzzle_type IN ('caesar_cipher', 'binary_morse', 'symbol_decoding', 'mirror_writing')
        """,
        (user_id,),
    ).fetchone()["c"]

    acrostic_completed = conn.execute(
        """
        SELECT COUNT(*) AS c FROM progress p
        JOIN challenges ch ON p.challenge_id = ch.challenge_id
        WHERE p.user_id = ? AND p.status = 'completed'
          AND ch.puzzle_type = 'acrostic'
        """,
        (user_id,),
    ).fetchone()["c"]

    image_completed = conn.execute(
        """
        SELECT COUNT(*) AS c FROM progress p
        JOIN challenges ch ON p.challenge_id = ch.challenge_id
        WHERE p.user_id = ? AND p.status = 'completed'
          AND ch.puzzle_type = 'image_mystery'
        """,
        (user_id,),
    ).fetchone()["c"]

    vaults_escaped = conn.execute(
        "SELECT COUNT(*) AS c FROM room_completions WHERE user_id = ?", (user_id,)
    ).fetchone()["c"]

    newly_unlocked = []

    for ach in all_achievements:
        if ach["achievement_id"] in existing_ids:
            continue

        ctype = ach["criteria_type"]
        cval = ach["criteria_value"]
        qualified = False

        if ctype == "total_completed" and total_completed >= cval:
            qualified = True
        elif ctype == "investigation_completed" and investigation_completed >= cval:
            qualified = True
        elif ctype == "cipher_completed" and cipher_completed >= cval:
            qualified = True
        elif ctype == "acrostic_completed" and acrostic_completed >= cval:
            qualified = True
        elif ctype == "image_completed" and image_completed >= cval:
            qualified = True
        elif ctype == "vault_escaped" and vaults_escaped >= cval:
            qualified = True
        elif (
            ctype == "no_hint_solve"
            and just_completed_challenge is not None
            and hints_used_on_challenge == 0
        ):
            qualified = True
        elif ctype == "speed_solve" and completed_fast:
            qualified = True

        if qualified:
            conn.execute(
                "INSERT OR IGNORE INTO user_achievements (user_id, achievement_id) VALUES (?, ?)",
                (user_id, ach["achievement_id"]),
            )
            log_activity(conn, user_id, f"Unlocked Achievement: {ach['name']}")
            newly_unlocked.append(
                {
                    "code": ach["code"],
                    "name": ach["name"],
                    "description": ach["description"],
                }
            )

    return newly_unlocked

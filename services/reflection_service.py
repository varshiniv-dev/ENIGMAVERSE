import sqlite3
from typing import Any, Dict, List, Optional, Tuple
from services.auth_service import log_activity

ALLOWED_IMPROVED_LOGIC = ("Yes, significantly.", "Somewhat.", "Not really.")
ALLOWED_SOLVE_SIMILAR = ("Definitely.", "Maybe.", "No.")


def validate_reflection_payload(data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
    what_learned = str(data.get("what_learned", "")).strip()
    approach_used = str(data.get("approach_used", "")).strip()
    most_challenging = str(data.get("most_challenging", "")).strip()
    comments = str(data.get("comments", "")).strip()

    if len(what_learned) < 5 or len(what_learned) > 1500:
        return False, "Please share what you learned (5 to 1500 characters).", {}
    if len(approach_used) < 5 or len(approach_used) > 1500:
        return False, "Please describe your solving approach (5 to 1500 characters).", {}
    if len(most_challenging) < 3 or len(most_challenging) > 1500:
        return False, "Please note the most challenging part (3 to 1500 characters).", {}
    if len(comments) > 1500:
        return False, "Additional comments cannot exceed 1500 characters.", {}

    try:
        difficulty_rating = int(data.get("difficulty_rating", 0))
        enjoyment_rating = int(data.get("enjoyment_rating", 0))
    except (TypeError, ValueError):
        return False, "Difficulty and enjoyment ratings must be numbers between 1 and 5.", {}

    if difficulty_rating not in (1, 2, 3, 4, 5):
        return False, "Difficulty rating must be between 1 and 5.", {}
    if enjoyment_rating not in (1, 2, 3, 4, 5):
        return False, "Enjoyment rating must be between 1 and 5.", {}

    improved_logic = str(data.get("improved_logic", "")).strip()
    if improved_logic not in ALLOWED_IMPROVED_LOGIC:
        return False, "Please select a valid option for logical thinking improvement.", {}

    solve_similar = str(data.get("solve_similar", "")).strip()
    if solve_similar not in ALLOWED_SOLVE_SIMILAR:
        return False, "Please select whether you would solve similar puzzles.", {}

    return True, "Valid", {
        "what_learned": what_learned,
        "approach_used": approach_used,
        "most_challenging": most_challenging,
        "difficulty_rating": difficulty_rating,
        "enjoyment_rating": enjoyment_rating,
        "improved_logic": improved_logic,
        "solve_similar": solve_similar,
        "comments": comments,
    }


def create_challenge_reflection(
    db: sqlite3.Connection,
    user_id: int,
    challenge_id: int,
    form_data: Dict[str, Any],
) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
    prog = db.execute(
        "SELECT status FROM progress WHERE user_id = ? AND challenge_id = ?",
        (user_id, challenge_id),
    ).fetchone()
    if not prog or prog["status"] != "completed":
        return False, "Complete the challenge before submitting a learning reflection.", None

    existing = db.execute(
        "SELECT reflection_id FROM learning_reflections WHERE user_id = ? AND challenge_id = ?",
        (user_id, challenge_id),
    ).fetchone()
    if existing:
        return False, "You have already submitted a reflection for this challenge. Edit it from your profile archive.", None

    ok, msg, cleaned = validate_reflection_payload(form_data)
    if not ok:
        return False, msg, None

    cur = db.execute(
        """
        INSERT INTO learning_reflections (
            user_id, challenge_id, what_learned, approach_used, most_challenging,
            difficulty_rating, enjoyment_rating, improved_logic, solve_similar, comments
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id, challenge_id, cleaned["what_learned"], cleaned["approach_used"],
            cleaned["most_challenging"], cleaned["difficulty_rating"],
            cleaned["enjoyment_rating"], cleaned["improved_logic"],
            cleaned["solve_similar"], cleaned["comments"],
        ),
    )
    ch = db.execute(
        "SELECT title FROM challenges WHERE challenge_id = ?", (challenge_id,)).fetchone()
    title = ch["title"] if ch else f"Challenge #{challenge_id}"
    log_activity(db, user_id, f"Recorded learning reflection for '{title}'")
    db.commit()

    row = db.execute(
        "SELECT * FROM learning_reflections WHERE reflection_id = ?",
        (cur.lastrowid,),
    ).fetchone()
    return True, "Learning reflection archived in your investigator dossier.", dict(row)


def create_programming_reflection(
    db: sqlite3.Connection,
    user_id: int,
    prog_challenge_id: int,
    form_data: Dict[str, Any],
) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
    prog = db.execute(
        "SELECT status FROM programming_progress WHERE user_id = ? AND prog_challenge_id = ?",
        (user_id, prog_challenge_id),
    ).fetchone()
    if not prog or prog["status"] != "completed":
        return False, "Complete the Code Lab trial before submitting a learning reflection.", None

    existing = db.execute(
        "SELECT reflection_id FROM learning_reflections WHERE user_id = ? AND prog_challenge_id = ?",
        (user_id, prog_challenge_id),
    ).fetchone()
    if existing:
        return False, "Reflection already recorded for this Code Lab trial.", None

    ok, msg, cleaned = validate_reflection_payload(form_data)
    if not ok:
        return False, msg, None

    cur = db.execute(
        """
        INSERT INTO learning_reflections (
            user_id, prog_challenge_id, what_learned, approach_used, most_challenging,
            difficulty_rating, enjoyment_rating, improved_logic, solve_similar, comments
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id, prog_challenge_id, cleaned["what_learned"], cleaned["approach_used"],
            cleaned["most_challenging"], cleaned["difficulty_rating"],
            cleaned["enjoyment_rating"], cleaned["improved_logic"],
            cleaned["solve_similar"], cleaned["comments"],
        ),
    )
    ch = db.execute(
        "SELECT title FROM programming_challenges WHERE prog_challenge_id = ?",
        (prog_challenge_id,),
    ).fetchone()
    title = ch["title"] if ch else f"Code Lab #{prog_challenge_id}"
    log_activity(db, user_id, f"Recorded Code Lab reflection for '{title}'")
    db.commit()

    row = db.execute(
        "SELECT * FROM learning_reflections WHERE reflection_id = ?",
        (cur.lastrowid,),
    ).fetchone()
    return True, "Code Lab reflection archived in your investigator dossier.", dict(row)


def update_reflection(
    db: sqlite3.Connection,
    reflection_id: int,
    user_id: int,
    form_data: Dict[str, Any],
) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
    existing = db.execute(
        "SELECT * FROM learning_reflections WHERE reflection_id = ?",
        (reflection_id,),
    ).fetchone()
    if not existing:
        return False, "Reflection record not found.", None
    if existing["user_id"] != user_id:
        return False, "Unauthorized: You may only edit your own reflections.", None

    ok, msg, cleaned = validate_reflection_payload(form_data)
    if not ok:
        return False, msg, None

    db.execute(
        """
        UPDATE learning_reflections
        SET what_learned = ?, approach_used = ?, most_challenging = ?,
            difficulty_rating = ?, enjoyment_rating = ?, improved_logic = ?,
            solve_similar = ?, comments = ?, updated_at = datetime('now')
        WHERE reflection_id = ? AND user_id = ?
        """,
        (
            cleaned["what_learned"], cleaned["approach_used"], cleaned["most_challenging"],
            cleaned["difficulty_rating"], cleaned["enjoyment_rating"],
            cleaned["improved_logic"], cleaned["solve_similar"],
            cleaned["comments"], reflection_id, user_id,
        ),
    )
    db.commit()

    updated = db.execute(
        "SELECT * FROM learning_reflections WHERE reflection_id = ?",
        (reflection_id,),
    ).fetchone()
    return True, "Learning reflection updated.", dict(updated)


def get_reflection_for_challenge(
    db: sqlite3.Connection, user_id: int, challenge_id: int
) -> Optional[Dict[str, Any]]:
    row = db.execute(
        "SELECT * FROM learning_reflections WHERE user_id = ? AND challenge_id = ?",
        (user_id, challenge_id),
    ).fetchone()
    return dict(row) if row else None


def get_reflection_for_programming(
    db: sqlite3.Connection, user_id: int, prog_challenge_id: int
) -> Optional[Dict[str, Any]]:
    row = db.execute(
        "SELECT * FROM learning_reflections WHERE user_id = ? AND prog_challenge_id = ?",
        (user_id, prog_challenge_id),
    ).fetchone()
    return dict(row) if row else None


def get_user_reflections(db: sqlite3.Connection, user_id: int) -> List[Dict[str, Any]]:
    rows = db.execute(
        """
        SELECT r.*,
               COALESCE(ch.title, pc.title) AS challenge_title,
               COALESCE(ch.difficulty, pc.difficulty) AS difficulty,
               COALESCE(cat.category_name, 'Programming Dimension') AS category_name
        FROM learning_reflections r
        LEFT JOIN challenges ch ON r.challenge_id = ch.challenge_id
        LEFT JOIN categories cat ON ch.category_id = cat.category_id
        LEFT JOIN programming_challenges pc ON r.prog_challenge_id = pc.prog_challenge_id
        WHERE r.user_id = ?
        ORDER BY r.created_at DESC, r.reflection_id DESC
        """,
        (user_id,),
    ).fetchall()
    return [dict(r) for r in rows]


def get_pending_reflections(db: sqlite3.Connection, user_id: int) -> List[Dict[str, Any]]:
    rows = db.execute(
        """
        SELECT ch.challenge_id, ch.title, ch.difficulty, cat.category_name, p.completed_at
        FROM progress p
        JOIN challenges ch ON p.challenge_id = ch.challenge_id
        JOIN categories cat ON ch.category_id = cat.category_id
        WHERE p.user_id = ? AND p.status = 'completed'
          AND ch.challenge_id NOT IN (
              SELECT challenge_id FROM learning_reflections
              WHERE user_id = ? AND challenge_id IS NOT NULL
          )
        ORDER BY p.completed_at DESC
        """,
        (user_id, user_id),
    ).fetchall()
    return [dict(r) for r in rows]


def get_admin_reflection_analytics(db: sqlite3.Connection) -> Dict[str, Any]:
    """Aggregated anonymized reflection analytics for the Admin Dashboard."""
    summary = db.execute(
        """
        SELECT COUNT(*) AS total_reflections,
               ROUND(AVG(difficulty_rating), 2) AS avg_difficulty,
               ROUND(AVG(enjoyment_rating), 2) AS avg_enjoyment
        FROM learning_reflections
        """
    ).fetchone()

    logic_trends = db.execute(
        """
        SELECT improved_logic AS label, COUNT(*) AS count
        FROM learning_reflections
        GROUP BY improved_logic
        ORDER BY count DESC
        """
    ).fetchall()

    hardest = db.execute(
        """
        SELECT COALESCE(ch.title, pc.title) AS title,
               ROUND(AVG(r.difficulty_rating), 2) AS avg_diff,
               ROUND(AVG(r.enjoyment_rating), 2) AS avg_enj,
               COUNT(*) AS responses
        FROM learning_reflections r
        LEFT JOIN challenges ch ON r.challenge_id = ch.challenge_id
        LEFT JOIN programming_challenges pc ON r.prog_challenge_id = pc.prog_challenge_id
        GROUP BY COALESCE(ch.title, pc.title)
        ORDER BY avg_diff DESC, responses DESC
        LIMIT 5
        """
    ).fetchall()

    most_enjoyable = db.execute(
        """
        SELECT COALESCE(ch.title, pc.title) AS title,
               ROUND(AVG(r.enjoyment_rating), 2) AS avg_enj,
               COUNT(*) AS responses
        FROM learning_reflections r
        LEFT JOIN challenges ch ON r.challenge_id = ch.challenge_id
        LEFT JOIN programming_challenges pc ON r.prog_challenge_id = pc.prog_challenge_id
        GROUP BY COALESCE(ch.title, pc.title)
        ORDER BY avg_enj DESC, responses DESC
        LIMIT 5
        """
    ).fetchall()

    return {
        "total_reflections": summary["total_reflections"] or 0,
        "avg_difficulty": summary["avg_difficulty"] or 0.0,
        "avg_enjoyment": summary["avg_enjoyment"] or 0.0,
        "logic_trends": [dict(r) for r in logic_trends],
        "hardest_challenges": [dict(r) for r in hardest],
        "most_enjoyable_challenges": [dict(r) for r in most_enjoyable],
    }

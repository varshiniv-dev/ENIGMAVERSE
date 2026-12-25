import sqlite3
from typing import Any, Dict, List
from services.scoring_service import calculate_level, get_rank_title

CHARACTERS: Dict[str, Dict[str, str]] = {
    "nyx": {
        "id": "nyx",
        "name": "Detective Nyx",
        "role": "Lead Investigation Director",
        "accent": "#d4af37",
        "badge": "HQ COMMAND",
        "intro": "Welcome to ENIGMAVERSE, Investigator. Every locked vault, encrypted dispatch, and anomalous log tells a story—follow the evidence.",
    },
    "cipher": {
        "id": "cipher",
        "name": "Professor Cipher",
        "role": "Chief Cryptographer & Logic Theorist",
        "accent": "#9e2a3b",
        "badge": "PUZZLE DIMENSION",
        "intro": "Patterns hide in plain sight. Strip away the noise, test your hypothesis against the constraints, and the plaintext will surrender.",
    },
    "raven": {
        "id": "raven",
        "name": "Agent Raven",
        "role": "Field Forensics & Case Specialist",
        "accent": "#c084fc",
        "badge": "CRIME DIVISION",
        "intro": "Alibis crack when timelines collide. Cross-examine every witness statement against physical evidence before naming your prime suspect.",
    },
    "byte": {
        "id": "byte",
        "name": "Byte",
        "role": "Code Lab AI & Algorithmic Architect",
        "accent": "#38bdf8",
        "badge": "CODE LAB",
        "intro": "Booting Python sandbox... Clean logic beats brute force every time. Write deterministic functions, verify edge cases, and claim your XP.",
    },
    "archivist": {
        "id": "archivist",
        "name": "The Archivist",
        "role": "Keeper of Dossiers & Commendations",
        "accent": "#eab308",
        "badge": "GRAND ARCHIVE",
        "intro": "Every solved trial and reflection etches your legacy into the Bureau ledger. Review your mastery metrics and refine your craft.",
    },
}


def get_character_briefing(character_key: str, custom_line: str = "") -> Dict[str, str]:
    char = dict(CHARACTERS.get(character_key, CHARACTERS["nyx"]))
    if custom_line:
        char["dialogue"] = custom_line
    else:
        char["dialogue"] = char["intro"]
    return char


def get_world_map_locations(db: sqlite3.Connection, user_id: int) -> List[Dict[str, Any]]:
    """Computes live completion metrics for all 7 ENIGMAVERSE world map sectors."""
    inv_total = db.execute(
        """
        SELECT COUNT(*) AS c FROM challenges ch
        JOIN categories cat ON ch.category_id = cat.category_id
        WHERE ch.is_active = 1 AND cat.category_name = 'Investigation Mode'
        """
    ).fetchone()["c"]
    inv_done = db.execute(
        """
        SELECT COUNT(*) AS c FROM progress p
        JOIN challenges ch ON p.challenge_id = ch.challenge_id
        JOIN categories cat ON ch.category_id = cat.category_id
        WHERE p.user_id = ? AND p.status = 'completed' AND cat.category_name = 'Investigation Mode'
        """,
        (user_id,),
    ).fetchone()["c"]

    puz_total = db.execute(
        """
        SELECT COUNT(*) AS c FROM challenges ch
        JOIN categories cat ON ch.category_id = cat.category_id
        WHERE ch.is_active = 1 AND cat.category_name = 'Puzzle Dimension'
        """
    ).fetchone()["c"]
    puz_done = db.execute(
        """
        SELECT COUNT(*) AS c FROM progress p
        JOIN challenges ch ON p.challenge_id = ch.challenge_id
        JOIN categories cat ON ch.category_id = cat.category_id
        WHERE p.user_id = ? AND p.status = 'completed' AND cat.category_name = 'Puzzle Dimension'
        """,
        (user_id,),
    ).fetchone()["c"]

    vault_total = db.execute(
        "SELECT COUNT(*) AS c FROM rooms WHERE is_active = 1").fetchone()["c"]
    vault_done = db.execute(
        "SELECT COUNT(*) AS c FROM room_completions WHERE user_id = ?", (user_id,)
    ).fetchone()["c"]

    prog_total = db.execute(
        "SELECT COUNT(*) AS c FROM programming_challenges WHERE is_active = 1"
    ).fetchone()["c"]
    prog_done = db.execute(
        "SELECT COUNT(*) AS c FROM programming_progress WHERE user_id = ? AND status = 'completed'",
        (user_id,),
    ).fetchone()["c"]

    ach_total = db.execute(
        "SELECT COUNT(*) AS c FROM achievements").fetchone()["c"]
    ach_done = db.execute(
        "SELECT COUNT(*) AS c FROM user_achievements WHERE user_id = ?", (user_id,)
    ).fetchone()["c"]

    ref_done = db.execute(
        "SELECT COUNT(*) AS c FROM learning_reflections WHERE user_id = ?", (user_id,)
    ).fetchone()["c"]

    total_missions = inv_total + puz_total + prog_total
    total_solved = inv_done + puz_done + prog_done

    def pct(done: int, total: int) -> int:
        return int(round((done / total) * 100)) if total > 0 else 0

    return [
        {
            "code": "SECTOR 01",
            "title": "Investigation Headquarters",
            "guide": "Detective Nyx",
            "icon": "bi-compass-fill",
            "description": "Central command briefing, daily missions, active case leads, and Bureau status.",
            "endpoint": "main.dashboard",
            "completed": total_solved,
            "total": total_missions,
            "percent": pct(total_solved, total_missions),
            "unlocked": True,
        },
        {
            "code": "SECTOR 02",
            "title": "Crime Investigation Division",
            "guide": "Agent Raven",
            "icon": "bi-search",
            "description": "Multi-suspect detective dossiers requiring forensic timeline and motive deduction.",
            "endpoint": "game.investigations",
            "completed": inv_done,
            "total": inv_total,
            "percent": pct(inv_done, inv_total),
            "unlocked": True,
        },
        {
            "code": "SECTOR 03",
            "title": "Puzzle Dimension",
            "guide": "Professor Cipher",
            "icon": "bi-grid-3x3-gap-fill",
            "description": "Cryptographic ciphers, logic grids, riddles, sequences, and signal decoding trials.",
            "endpoint": "game.puzzles",
            "completed": puz_done,
            "total": puz_total,
            "percent": pct(puz_done, puz_total),
            "unlocked": True,
        },
        {
            "code": "SECTOR 04",
            "title": "Secret Vault",
            "guide": "Detective Nyx",
            "icon": "bi-safe2-fill",
            "description": "Sequential multi-stage escape chambers guarding encrypted master passcodes.",
            "endpoint": "game.vault",
            "completed": vault_done,
            "total": vault_total,
            "percent": pct(vault_done, vault_total),
            "unlocked": True,
        },
        {
            "code": "SECTOR 05",
            "title": "Code Lab",
            "guide": "Byte",
            "icon": "bi-code-slash",
            "description": "Sandboxed Python forensics laboratory spanning 12 algorithmic modules.",
            "endpoint": "game.programming_list",
            "completed": prog_done,
            "total": prog_total,
            "percent": pct(prog_done, prog_total),
            "unlocked": True,
        },
        {
            "code": "SECTOR 06",
            "title": "Achievement Gallery",
            "guide": "The Archivist",
            "icon": "bi-trophy-fill",
            "description": "Commendation medals earned across investigations, ciphers, vaults, and Python trials.",
            "endpoint": "main.achievements",
            "completed": ach_done,
            "total": ach_total,
            "percent": pct(ach_done, ach_total),
            "unlocked": True,
        },
        {
            "code": "SECTOR 07",
            "title": "Investigator Archive",
            "guide": "The Archivist",
            "icon": "bi-journal-bookmark-fill",
            "description": "Personal dossier, learning reflection logs, and Chart.js mastery analytics.",
            "endpoint": "main.learning_journey",
            "completed": ref_done,
            "total": max(total_solved, 1),
            "percent": pct(ref_done, total_solved) if total_solved > 0 else 0,
            "unlocked": True,
        },
    ]


def get_learning_journey_analytics(db: sqlite3.Connection, user_id: int) -> Dict[str, Any]:
    """Builds real database-backed analytics for the Chart.js My Learning Journey page."""
    user = db.execute(
        "SELECT username, total_xp, current_streak, longest_streak FROM users WHERE user_id = ?",
        (user_id,),
    ).fetchone()
    total_xp = user["total_xp"] if user else 0
    level = calculate_level(total_xp)

    puzzles_completed = db.execute(
        "SELECT COUNT(*) AS c FROM progress WHERE user_id = ? AND status = 'completed'",
        (user_id,),
    ).fetchone()["c"]

    prog_completed = db.execute(
        "SELECT COUNT(*) AS c FROM programming_progress WHERE user_id = ? AND status = 'completed'",
        (user_id,),
    ).fetchone()["c"]

    puzzle_attempts = db.execute(
        "SELECT COUNT(*) AS c FROM attempts WHERE user_id = ?", (user_id,)
    ).fetchone()["c"]
    prog_attempts = db.execute(
        "SELECT COALESCE(SUM(attempts), 0) AS c FROM programming_progress WHERE user_id = ?",
        (user_id,),
    ).fetchone()["c"]

    total_attempts = puzzle_attempts + prog_attempts
    successful_attempts = puzzles_completed + prog_completed

    ref_stats = db.execute(
        """
        SELECT COUNT(*) AS count,
               ROUND(AVG(difficulty_rating), 2) AS avg_diff,
               ROUND(AVG(enjoyment_rating), 2) AS avg_enj
        FROM learning_reflections
        WHERE user_id = ?
        """,
        (user_id,),
    ).fetchone()

    # Category & Topic breakdown
    cat_rows = db.execute(
        """
        SELECT cat.category_name AS label, COUNT(*) AS count
        FROM progress p
        JOIN challenges ch ON p.challenge_id = ch.challenge_id
        JOIN categories cat ON ch.category_id = cat.category_id
        WHERE p.user_id = ? AND p.status = 'completed'
        GROUP BY cat.category_name
        """,
        (user_id,),
    ).fetchall()

    topic_labels = [r["label"] for r in cat_rows]
    topic_counts = [r["count"] for r in cat_rows]
    if prog_completed > 0:
        topic_labels.append("Programming Dimension")
        topic_counts.append(prog_completed)

    prog_topics = db.execute(
        """
        SELECT pc.topic, pc.title, pc.difficulty, pp.score_awarded, pp.completed_at
        FROM programming_progress pp
        JOIN programming_challenges pc ON pp.prog_challenge_id = pc.prog_challenge_id
        WHERE pp.user_id = ? AND pp.status = 'completed'
        ORDER BY pp.completed_at DESC
        """,
        (user_id,),
    ).fetchall()

    # Weekly completions (last 7 days)
    weekly_rows = db.execute(
        """
        SELECT date(completed_at) AS day, COUNT(*) AS cnt
        FROM (
            SELECT completed_at FROM progress WHERE user_id = ? AND status = 'completed' AND completed_at IS NOT NULL
            UNION ALL
            SELECT completed_at FROM programming_progress WHERE user_id = ? AND status = 'completed' AND completed_at IS NOT NULL
        )
        WHERE date(completed_at) >= date('now', '-6 days')
        GROUP BY date(completed_at)
        ORDER BY day ASC
        """,
        (user_id, user_id),
    ).fetchall()
    weekly_map = {r["day"]: r["cnt"] for r in weekly_rows}

    days_list = db.execute(
        """
        WITH RECURSIVE dates(d) AS (
            SELECT date('now', '-6 days')
            UNION ALL
            SELECT date(d, '+1 day') FROM dates WHERE d < date('now')
        )
        SELECT d FROM dates
        """
    ).fetchall()
    weekly_labels = [r["d"][5:] for r in days_list]  # MM-DD
    weekly_values = [weekly_map.get(r["d"], 0) for r in days_list]

    recent_reflections = db.execute(
        """
        SELECT r.*,
               COALESCE(ch.title, pc.title) AS challenge_title
        FROM learning_reflections r
        LEFT JOIN challenges ch ON r.challenge_id = ch.challenge_id
        LEFT JOIN programming_challenges pc ON r.prog_challenge_id = pc.prog_challenge_id
        WHERE r.user_id = ?
        ORDER BY r.created_at DESC
        LIMIT 5
        """,
        (user_id,),
    ).fetchall()

    return {
        "level": level,
        "rank_title": get_rank_title(level),
        "total_xp": total_xp,
        "current_streak": user["current_streak"] if user else 0,
        "longest_streak": user["longest_streak"] if user else 0,
        "puzzles_completed": puzzles_completed,
        "prog_completed": prog_completed,
        "total_completed": successful_attempts,
        "total_attempts": total_attempts,
        "successful_attempts": successful_attempts,
        "avg_difficulty": ref_stats["avg_diff"] or 0.0,
        "avg_enjoyment": ref_stats["avg_enj"] or 0.0,
        "reflection_count": ref_stats["count"] or 0,
        "topic_labels": topic_labels,
        "topic_counts": topic_counts,
        "prog_topics": [dict(r) for r in prog_topics],
        "weekly_labels": weekly_labels,
        "weekly_values": weekly_values,
        "recent_reflections": [dict(r) for r in recent_reflections],
    }

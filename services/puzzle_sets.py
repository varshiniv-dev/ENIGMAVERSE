"""A puzzle's set is every puzzle of the same type, in the order they were made.
Solving one leads to the next in its set; the end of the set leads to the Puzzle Tab."""
from services.puzzle_catalog import describe


def puzzle_sequence(conn, user_id: int, challenge_id: int):
    current = conn.execute(
        """
        SELECT ch.puzzle_type, ch.room_id FROM challenges ch
        WHERE ch.challenge_id = ? AND ch.is_active = 1
        """,
        (challenge_id,),
    ).fetchone()
    if current is None or current["room_id"] is not None or current["puzzle_type"] == "detective_case":
        return None
    ptype = current["puzzle_type"]
    rows = conn.execute(
        """
        SELECT ch.challenge_id, ch.title, ch.difficulty, ch.base_xp,
               COALESCE(p.status, 'not_started') AS status
        FROM challenges ch
        LEFT JOIN progress p ON p.challenge_id = ch.challenge_id AND p.user_id = ?
        WHERE ch.puzzle_type = ? AND ch.is_active = 1 AND ch.room_id IS NULL
          AND ch.puzzle_type != 'detective_case'
        ORDER BY ch.challenge_id ASC
        """,
        (user_id, ptype),
    ).fetchall()
    items = [dict(r) for r in rows]
    index = next((i for i, it in enumerate(items) if it["challenge_id"] == challenge_id), None)
    if index is None:
        return None
    for i, it in enumerate(items):
        it["number"] = i + 1
    return {
        "set_name": describe(ptype)[0],
        "siblings": items,
        "index": index,
        "total": len(items),
        "next": items[index + 1] if index + 1 < len(items) else None,
    }

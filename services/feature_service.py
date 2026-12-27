"""Player-facing features from the Master Plan: daily puzzle, bookmarks,
field-journal notes and post-solve technique explanations."""
import hashlib
import sqlite3
from datetime import date as date_cls

NOTE_MAX_CHARS = 2000

# Technique explanations shown after a solve. Keys match puzzle_type values.
TECHNIQUE_NOTES = {
    "caesar_cipher": {
        "technique": "Caesar shift",
        "why": "Every letter is moved the same number of places along the alphabet, so one shift value decodes the whole message.",
        "tip": "Try shifts until you see a real word. Common words such as THE or AND reveal the shift quickly.",
    },
    "acrostic": {
        "technique": "Acrostic",
        "why": "The first letter of each line spells the hidden word, so reading only the line starts gives the answer.",
        "tip": "Write the first letter of every line in a column before anything else.",
    },
    "binary_morse": {
        "technique": "Binary and Morse decoding",
        "why": "Each group of bits (or each Morse symbol) maps to one character with a fixed table, so the message is a lookup.",
        "tip": "Split the signal into equal groups first. Then check the table for every group.",
    },
    "image_mystery": {
        "technique": "Visual enhancement",
        "why": "Faint details in an image become readable when contrast and brightness change, because the hidden shapes sit in narrow tonal ranges.",
        "tip": "Adjust contrast before zooming. Invert the image when the text looks like a negative.",
    },
    "logic_grid": {
        "technique": "Constraint elimination",
        "why": "Each clue rules out combinations. The answer is the only assignment that breaks no clue.",
        "tip": "Mark every impossible pairing in the grid. One unique solution remains once enough are crossed out.",
    },
    "map_mystery": {
        "technique": "Spatial triangulation",
        "why": "Two or more bearings cross at one point, which fixes the location.",
        "tip": "Draw each bearing as a line on the map. Where they meet is the answer.",
    },
    "mirror_writing": {
        "technique": "Reversed text",
        "why": "Mirror writing is ordinary text reversed, so reading it backwards or in a mirror recovers the message.",
        "tip": "If the words look wrong, read them from the end of the line.",
    },
    "number_sequence": {
        "technique": "Pattern in differences",
        "why": "Many sequences follow one rule, such as adding a growing step or repeating a pattern, and the rule predicts the next term.",
        "tip": "Write the differences between terms. If they are not constant, look at the differences of the differences.",
    },
    "pattern_recognition": {
        "technique": "Matrix rule",
        "why": "Each row or column follows the same transformation, so the missing cell is the one that completes that rule.",
        "tip": "Compare two complete rows. Whatever changes the same way in both is the rule.",
    },
    "riddle": {
        "technique": "Lateral reading",
        "why": "Riddles often use a word with two meanings. The answer is the meaning that fits every clue at once.",
        "tip": "Underline each clue and test each candidate against all of them, not just the first.",
    },
    "symbol_decoding": {
        "technique": "Symbol substitution",
        "why": "Each symbol stands for one letter in a fixed key, so the key turns the whole string into text.",
        "tip": "Find the most common symbol and test it against the most common letter in English (E).",
    },
    "timeline_puzzle": {
        "technique": "Chronological ordering",
        "why": "Each event has a time, and sorting by time gives the only order consistent with every fact.",
        "tip": "Place the events with a fixed time first, then fit the rest around them.",
    },
    "truth_lies": {
        "technique": "Consistency checking",
        "why": "If one statement is true, the other statements must follow. Testing each suspect as the truth-teller finds the one that stays consistent.",
        "tip": "Assume one person tells the truth, then check whether everyone else's statements break.",
    },
    "word_scramble": {
        "technique": "Anagram solving",
        "why": "The scrambled letters are a rearrangement of a real word, so any arrangement of them that forms a word is the answer.",
        "tip": "Look for common letter pairs such as TH, ING or ED, then build words around them.",
    },
    "audio_mystery": {
        "technique": "Signal pattern listening",
        "why": "A repeated sound pattern encodes information through its timing, so counting the beats gives the code.",
        "tip": "Count the gaps between sounds as well as the sounds themselves.",
    },
}

DEFAULT_TECHNIQUE = {
    "technique": "Structured deduction",
    "why": "Breaking the puzzle into small checks and testing each one removed the wrong answers until one remained.",
    "tip": "Write down what each clue rules in and out before committing to an answer.",
}


def get_technique_note(puzzle_type: str) -> dict:
    return TECHNIQUE_NOTES.get(puzzle_type, DEFAULT_TECHNIQUE)


def get_daily_puzzle(conn: sqlite3.Connection, day: date_cls | None = None):
    """Same puzzle for everyone on a given day; rotates through the Puzzle Dimension set."""
    day = day or date_cls.today()
    rows = conn.execute(
        """
        SELECT ch.challenge_id, ch.title, ch.description, ch.difficulty, ch.base_xp,
               ch.puzzle_type, cat.category_name
        FROM challenges ch
        JOIN categories cat ON ch.category_id = cat.category_id
        WHERE cat.category_name = 'Puzzle Dimension' AND ch.is_active = 1 AND ch.room_id IS NULL
          AND ch.payload_json NOT LIKE '%"series"%'
        ORDER BY ch.challenge_id ASC
        """
    ).fetchall()
    if not rows:
        return None
    digest = hashlib.sha256(day.isoformat().encode("utf-8")).hexdigest()
    return rows[int(digest, 16) % len(rows)]


def is_bookmarked(conn, user_id: int, challenge_id: int) -> bool:
    return conn.execute(
        "SELECT 1 FROM bookmarks WHERE user_id = ? AND challenge_id = ?",
        (user_id, challenge_id),
    ).fetchone() is not None


def toggle_bookmark(conn, user_id: int, challenge_id: int) -> bool:
    """Returns True if the puzzle is now bookmarked."""
    if is_bookmarked(conn, user_id, challenge_id):
        conn.execute(
            "DELETE FROM bookmarks WHERE user_id = ? AND challenge_id = ?",
            (user_id, challenge_id),
        )
        conn.commit()
        return False
    conn.execute(
        "INSERT INTO bookmarks (user_id, challenge_id) VALUES (?, ?)",
        (user_id, challenge_id),
    )
    conn.commit()
    return True


def get_note(conn, user_id: int, challenge_id: int) -> str:
    row = conn.execute(
        "SELECT note FROM journal_notes WHERE user_id = ? AND challenge_id = ?",
        (user_id, challenge_id),
    ).fetchone()
    return row["note"] if row else ""


def save_note(conn, user_id: int, challenge_id: int, note: str) -> tuple[bool, str]:
    clean = (note or "").strip()
    if len(clean) > NOTE_MAX_CHARS:
        return False, f"Notes are limited to {NOTE_MAX_CHARS} characters."
    if not clean:
        conn.execute(
            "DELETE FROM journal_notes WHERE user_id = ? AND challenge_id = ?",
            (user_id, challenge_id),
        )
    else:
        conn.execute(
            """
            INSERT INTO journal_notes (user_id, challenge_id, note, updated_at)
            VALUES (?, ?, ?, datetime('now'))
            ON CONFLICT(user_id, challenge_id)
            DO UPDATE SET note = excluded.note, updated_at = excluded.updated_at
            """,
            (user_id, challenge_id, clean),
        )
    conn.commit()
    return True, "Field notes saved."


def get_journal(conn, user_id: int) -> dict:
    saved_for_later = conn.execute(
        """
        SELECT ch.challenge_id, ch.title, ch.difficulty, ch.puzzle_type, ch.base_xp,
               COALESCE(p.status, 'not_started') AS status
        FROM bookmarks b
        JOIN challenges ch ON ch.challenge_id = b.challenge_id
        LEFT JOIN progress p ON p.challenge_id = ch.challenge_id AND p.user_id = b.user_id
        WHERE b.user_id = ?
          AND COALESCE(p.status, '') != 'completed'
        ORDER BY b.created_at DESC
        """,
        (user_id,),
    ).fetchall()

    notes = conn.execute(
        """
        SELECT ch.challenge_id, ch.title, ch.puzzle_type, n.note, n.updated_at
        FROM journal_notes n
        JOIN challenges ch ON ch.challenge_id = n.challenge_id
        WHERE n.user_id = ?
        ORDER BY n.updated_at DESC
        """,
        (user_id,),
    ).fetchall()

    solved = conn.execute(
        """
        SELECT ch.puzzle_type, COUNT(*) AS solved_count
        FROM progress p
        JOIN challenges ch ON ch.challenge_id = p.challenge_id
        WHERE p.user_id = ? AND p.status = 'completed' AND ch.puzzle_type != 'detective_case'
        GROUP BY ch.puzzle_type
        ORDER BY solved_count DESC
        """,
        (user_id,),
    ).fetchall()

    techniques = []
    for row in solved:
        note = get_technique_note(row["puzzle_type"])
        techniques.append({
            "puzzle_type": row["puzzle_type"],
            "technique": note["technique"],
            "why": note["why"],
            "tip": note["tip"],
            "solved_count": row["solved_count"],
        })

    return {
        "saved_for_later": [dict(r) for r in saved_for_later],
        "notes": [dict(r) for r in notes],
        "techniques": techniques,
    }

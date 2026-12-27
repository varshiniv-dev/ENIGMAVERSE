import os
import sqlite3
from flask import current_app, g

SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    username TEXT NOT NULL UNIQUE COLLATE NOCASE,
    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'player' CHECK(role IN ('player', 'admin')),
    account_status TEXT NOT NULL DEFAULT 'active' CHECK(account_status IN ('active', 'suspended')),
    total_xp INTEGER NOT NULL DEFAULT 0 CHECK(total_xp >= 0),
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    last_login TEXT
);

CREATE TABLE IF NOT EXISTS categories (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT NOT NULL UNIQUE,
    description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS rooms (
    room_id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL UNIQUE,
    description TEXT NOT NULL,
    difficulty TEXT NOT NULL CHECK(difficulty IN ('Easy', 'Medium', 'Hard')),
    final_code_hash TEXT NOT NULL,
    final_code_salt TEXT NOT NULL,
    bonus_xp INTEGER NOT NULL DEFAULT 300,
    is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0, 1))
);

CREATE TABLE IF NOT EXISTS challenges (
    challenge_id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id INTEGER NOT NULL,
    room_id INTEGER,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    difficulty TEXT NOT NULL CHECK(difficulty IN ('Easy', 'Medium', 'Hard')),
    puzzle_type TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    answer_hash TEXT NOT NULL,
    salt TEXT NOT NULL,
    alias_hashes_json TEXT NOT NULL DEFAULT '[]',
    case_sensitive INTEGER NOT NULL DEFAULT 0 CHECK(case_sensitive IN (0, 1)),
    base_xp INTEGER NOT NULL DEFAULT 50 CHECK(base_xp > 0),
    time_limit_sec INTEGER NOT NULL DEFAULT 0 CHECK(time_limit_sec >= 0),
    stage_no INTEGER NOT NULL DEFAULT 0 CHECK(stage_no >= 0),
    is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (category_id) REFERENCES categories(category_id) ON DELETE RESTRICT,
    FOREIGN KEY (room_id) REFERENCES rooms(room_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS hints (
    hint_id INTEGER PRIMARY KEY AUTOINCREMENT,
    challenge_id INTEGER NOT NULL,
    hint_order INTEGER NOT NULL CHECK(hint_order IN (1, 2, 3)),
    hint_text TEXT NOT NULL,
    UNIQUE(challenge_id, hint_order),
    FOREIGN KEY (challenge_id) REFERENCES challenges(challenge_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS progress (
    progress_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    challenge_id INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'in_progress' CHECK(status IN ('in_progress', 'completed')),
    started_at TEXT NOT NULL DEFAULT (datetime('now')),
    completed_at TEXT,
    hints_used INTEGER NOT NULL DEFAULT 0 CHECK(hints_used >= 0 AND hints_used <= 3),
    attempts INTEGER NOT NULL DEFAULT 0 CHECK(attempts >= 0),
    score_awarded INTEGER NOT NULL DEFAULT 0 CHECK(score_awarded >= 0),
    UNIQUE(user_id, challenge_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (challenge_id) REFERENCES challenges(challenge_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS attempts (
    attempt_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    challenge_id INTEGER NOT NULL,
    submitted_answer TEXT NOT NULL,
    is_correct INTEGER NOT NULL CHECK(is_correct IN (0, 1)),
    timestamp TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (challenge_id) REFERENCES challenges(challenge_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS room_completions (
    completion_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    room_id INTEGER NOT NULL,
    completed_at TEXT NOT NULL DEFAULT (datetime('now')),
    total_time_sec INTEGER NOT NULL DEFAULT 0,
    total_attempts INTEGER NOT NULL DEFAULT 1,
    bonus_awarded INTEGER NOT NULL DEFAULT 0,
    UNIQUE(user_id, room_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (room_id) REFERENCES rooms(room_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS bookmarks (
    user_id INTEGER NOT NULL,
    challenge_id INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    PRIMARY KEY (user_id, challenge_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (challenge_id) REFERENCES challenges(challenge_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS journal_notes (
    user_id INTEGER NOT NULL,
    challenge_id INTEGER NOT NULL,
    note TEXT NOT NULL,
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    PRIMARY KEY (user_id, challenge_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (challenge_id) REFERENCES challenges(challenge_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS scene_events (
    user_id INTEGER NOT NULL,
    scene_id TEXT NOT NULL,
    kind TEXT NOT NULL,
    ref TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    PRIMARY KEY (user_id, scene_id, kind, ref),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS achievements (
    achievement_id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL UNIQUE,
    description TEXT NOT NULL,
    criteria_type TEXT NOT NULL,
    criteria_value INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS user_achievements (
    user_id INTEGER NOT NULL,
    achievement_id INTEGER NOT NULL,
    earned_at TEXT NOT NULL DEFAULT (datetime('now')),
    PRIMARY KEY (user_id, achievement_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (achievement_id) REFERENCES achievements(achievement_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS activity_logs (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    action TEXT NOT NULL,
    timestamp TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS programming_challenges (
    prog_challenge_id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    topic TEXT NOT NULL,
    difficulty TEXT NOT NULL CHECK(difficulty IN ('Easy', 'Medium', 'Hard')),
    description TEXT NOT NULL,
    function_name TEXT NOT NULL,
    starter_code TEXT NOT NULL,
    hint_text TEXT NOT NULL,
    test_cases_json TEXT NOT NULL,
    base_xp INTEGER NOT NULL DEFAULT 120 CHECK(base_xp > 0),
    is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS programming_progress (
    prog_progress_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    prog_challenge_id INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'in_progress' CHECK(status IN ('in_progress', 'completed')),
    saved_code TEXT NOT NULL,
    attempts INTEGER NOT NULL DEFAULT 0,
    score_awarded INTEGER NOT NULL DEFAULT 0,
    completed_at TEXT,
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE(user_id, prog_challenge_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (prog_challenge_id) REFERENCES programming_challenges(prog_challenge_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_challenges_category ON challenges(category_id);
CREATE INDEX IF NOT EXISTS idx_challenges_room ON challenges(room_id, stage_no);
CREATE INDEX IF NOT EXISTS idx_progress_user ON progress(user_id, status);
CREATE INDEX IF NOT EXISTS idx_attempts_user_challenge ON attempts(user_id, challenge_id);
CREATE INDEX IF NOT EXISTS idx_users_xp ON users(total_xp DESC);
CREATE INDEX IF NOT EXISTS idx_logs_timestamp ON activity_logs(timestamp DESC);
"""


def create_connection(db_path: str) -> sqlite3.Connection:
    if db_path != ":memory:":
        os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        db_path = current_app.config["DATABASE_PATH"]
        g.db = create_connection(db_path)
    return g.db


def close_db(e=None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def _column_exists(conn: sqlite3.Connection, table_name: str, column_name: str) -> bool:
    cols = conn.execute(f"PRAGMA table_info({table_name})").fetchall()
    return any(col["name"] == column_name for col in cols)


def run_safe_migrations(conn: sqlite3.Connection) -> None:
    """Idempotent, non-destructive schema upgrades for existing EnigmaVerse DBs."""
    if _column_exists(conn, "users", "user_id"):
        if not _column_exists(conn, "users", "avatar_id"):
            conn.execute(
                "ALTER TABLE users ADD COLUMN avatar_id TEXT NOT NULL DEFAULT 'detective_1'"
            )
        if not _column_exists(conn, "users", "current_streak"):
            conn.execute(
                "ALTER TABLE users ADD COLUMN current_streak INTEGER NOT NULL DEFAULT 0"
            )
        if not _column_exists(conn, "users", "longest_streak"):
            conn.execute(
                "ALTER TABLE users ADD COLUMN longest_streak INTEGER NOT NULL DEFAULT 0"
            )
        if not _column_exists(conn, "users", "last_active_date"):
            conn.execute("ALTER TABLE users ADD COLUMN last_active_date TEXT")

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS learning_reflections (
            reflection_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            challenge_id INTEGER,
            prog_challenge_id INTEGER,
            what_learned TEXT NOT NULL,
            approach_used TEXT NOT NULL,
            most_challenging TEXT NOT NULL,
            difficulty_rating INTEGER NOT NULL CHECK (difficulty_rating BETWEEN 1 AND 5),
            enjoyment_rating INTEGER NOT NULL CHECK (enjoyment_rating BETWEEN 1 AND 5),
            improved_logic TEXT NOT NULL CHECK (
                improved_logic IN ('Yes, significantly.', 'Somewhat.', 'Not really.')
            ),
            solve_similar TEXT NOT NULL CHECK (
                solve_similar IN ('Definitely.', 'Maybe.', 'No.')
            ),
            comments TEXT DEFAULT '',
            created_at TEXT NOT NULL DEFAULT (datetime('now')),
            updated_at TEXT NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
            FOREIGN KEY (challenge_id) REFERENCES challenges(challenge_id) ON DELETE CASCADE
        );
        """
    )

    conn.execute(
        """
        CREATE UNIQUE INDEX IF NOT EXISTS idx_reflections_user_challenge
        ON learning_reflections(user_id, challenge_id)
        WHERE challenge_id IS NOT NULL;
        """
    )
    conn.execute(
        """
        CREATE UNIQUE INDEX IF NOT EXISTS idx_reflections_user_prog
        ON learning_reflections(user_id, prog_challenge_id)
        WHERE prog_challenge_id IS NOT NULL;
        """
    )
    conn.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_reflections_user_created
        ON learning_reflections(user_id, created_at DESC);
        """
    )


def init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA_SQL)
    run_safe_migrations(conn)
    conn.commit()

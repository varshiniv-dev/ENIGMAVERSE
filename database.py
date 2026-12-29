import os
import re
import sqlite3
from flask import current_app, g

try:
    import psycopg
except ImportError:  # local SQLite-only installs
    psycopg = None

IntegrityError = (sqlite3.IntegrityError,) if psycopg is None else (sqlite3.IntegrityError, psycopg.IntegrityError)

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
    last_login TEXT,
    avatar_id TEXT NOT NULL DEFAULT 'detective_1',
    current_streak INTEGER NOT NULL DEFAULT 0,
    longest_streak INTEGER NOT NULL DEFAULT 0,
    last_active_date TEXT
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
    improved_logic TEXT NOT NULL CHECK (improved_logic IN ('Yes, significantly.', 'Somewhat.', 'Not really.')),
    solve_similar TEXT NOT NULL CHECK (solve_similar IN ('Definitely.', 'Maybe.', 'No.')),
    comments TEXT DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (challenge_id) REFERENCES challenges(challenge_id) ON DELETE CASCADE
);
CREATE UNIQUE INDEX IF NOT EXISTS idx_reflections_user_challenge ON learning_reflections(user_id, challenge_id) WHERE challenge_id IS NOT NULL;
CREATE UNIQUE INDEX IF NOT EXISTS idx_reflections_user_prog ON learning_reflections(user_id, prog_challenge_id) WHERE prog_challenge_id IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_reflections_user_created ON learning_reflections(user_id, created_at DESC);

CREATE TABLE IF NOT EXISTS doc_highlights (
    user_id INTEGER NOT NULL,
    challenge_id INTEGER NOT NULL,
    evidence_id TEXT NOT NULL,
    phrase TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    PRIMARY KEY (user_id, challenge_id, evidence_id, phrase),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (challenge_id) REFERENCES challenges(challenge_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS push_subscriptions (
    endpoint TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL,
    p256dh TEXT NOT NULL,
    auth TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS board_items (
    user_id INTEGER NOT NULL,
    challenge_id INTEGER NOT NULL,
    evidence_id TEXT NOT NULL,
    PRIMARY KEY (user_id, challenge_id, evidence_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (challenge_id) REFERENCES challenges(challenge_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS board_links (
    user_id INTEGER NOT NULL,
    challenge_id INTEGER NOT NULL,
    a TEXT NOT NULL,
    b TEXT NOT NULL,
    PRIMARY KEY (user_id, challenge_id, a, b),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (challenge_id) REFERENCES challenges(challenge_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_challenges_category ON challenges(category_id);
CREATE INDEX IF NOT EXISTS idx_challenges_room ON challenges(room_id, stage_no);
CREATE INDEX IF NOT EXISTS idx_progress_user ON progress(user_id, status);
CREATE INDEX IF NOT EXISTS idx_attempts_user_challenge ON attempts(user_id, challenge_id);
CREATE INDEX IF NOT EXISTS idx_users_xp ON users(total_xp DESC);
CREATE INDEX IF NOT EXISTS idx_logs_timestamp ON activity_logs(timestamp DESC);
"""



PG_FUNCTIONS = """
CREATE OR REPLACE FUNCTION enigma_now() RETURNS TEXT AS $$
  SELECT to_char(now() AT TIME ZONE 'UTC', 'YYYY-MM-DD HH24:MI:SS')
$$ LANGUAGE SQL STABLE;
"""


def _pg_schema() -> str:
    s = SCHEMA_SQL.replace("PRAGMA foreign_keys = ON;", "")
    s = s.replace("INTEGER PRIMARY KEY AUTOINCREMENT", "SERIAL PRIMARY KEY")
    s = s.replace("UNIQUE COLLATE NOCASE", "")
    s = s.replace("DEFAULT (datetime('now'))", "DEFAULT (enigma_now())")
    s += (
        "\nCREATE UNIQUE INDEX IF NOT EXISTS users_username_uq ON users (lower(username));"
        "\nCREATE UNIQUE INDEX IF NOT EXISTS users_email_uq ON users (lower(email));\n"
    )
    return PG_FUNCTIONS + s


PG_SCHEMA_SQL = None  # built lazily so SQLite-only installs never touch it


def using_postgres() -> bool:
    return bool(os.environ.get("DATABASE_URL"))


def _translate(sql: str):
    """Converts the SQLite-only syntax used across the app into PostgreSQL."""
    ignore = bool(re.search(r"INSERT\s+OR\s+IGNORE\s+INTO", sql, re.IGNORECASE))
    sql = re.sub(r"INSERT\s+OR\s+IGNORE\s+INTO", "INSERT INTO", sql, flags=re.IGNORECASE)
    sql = sql.replace("datetime('now')", "enigma_now()")
    if ignore and "ON CONFLICT" not in sql.upper():
        sql = sql.rstrip().rstrip(";") + " ON CONFLICT DO NOTHING"
    sql = sql.replace("%", "%%")  # literal percent signs (e.g. LIKE patterns) must be escaped
    sql = sql.replace("?", "%s")
    return sql, ignore


class _PgRow(tuple):
    """Behaves like sqlite3.Row: by name (row["x"]), by position, unpacking gives values."""

    def __getitem__(self, key):
        if isinstance(key, str):
            return tuple.__getitem__(self, self._names.index(key))
        return tuple.__getitem__(self, key)

    def keys(self):
        return list(self._names)

    def get(self, key, default=None):
        return self[key] if key in self._names else default


def _pg_row_factory(cursor):
    if cursor.description is None:  # statements that return no rows, such as CREATE TABLE
        return lambda values: values
    names = [col.name for col in cursor.description]

    def make(values):
        row = _PgRow(values)
        row._names = names
        return row

    return make


class _PgCursor:
    def __init__(self, cur, lastrowid=None):
        self._cur = cur
        self._lastrowid = lastrowid

    def fetchone(self):
        return self._cur.fetchone()

    def fetchall(self):
        return self._cur.fetchall()

    def fetchmany(self, size=None):
        return self._cur.fetchmany(size) if size else self._cur.fetchmany()

    def __iter__(self):
        return iter(self._cur.fetchall())

    @property
    def rowcount(self):
        return self._cur.rowcount

    @property
    def lastrowid(self):
        """Matches sqlite3: the id of the row this INSERT just created."""
        return self._lastrowid


class PgConnection:
    """A small sqlite3-compatible wrapper around psycopg, so services need no changes."""

    def __init__(self, url: str):
        self._conn = psycopg.connect(url, row_factory=_pg_row_factory)

    def execute(self, sql: str, params=None):
        sql_t, _ = _translate(sql)
        is_insert = sql_t.lstrip().upper().startswith("INSERT")
        lastrowid = None
        cur = self._conn.cursor()
        if is_insert and "RETURNING" not in sql_t.upper():
            # Ask for the new row straight away, so the id is right even if more inserts follow.
            cur.execute(sql_t.rstrip().rstrip(";") + " RETURNING *", tuple(params or ()))
            row = cur.fetchone()
            lastrowid = row[0] if row else None
            return _PgCursor(cur, lastrowid)
        cur.execute(sql_t, tuple(params or ()))
        return _PgCursor(cur, lastrowid)

    def executescript(self, script: str) -> None:
        self._conn.execute(script)

    def commit(self) -> None:
        self._conn.commit()

    def rollback(self) -> None:
        self._conn.rollback()

    def close(self) -> None:
        self._conn.close()


def create_connection(db_path: str):
    if using_postgres():
        return PgConnection(os.environ["DATABASE_URL"])
    if db_path != ":memory:":
        os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def get_db():
    if "db" not in g:
        if using_postgres():
            g.db = PgConnection(os.environ["DATABASE_URL"])
        else:
            g.db = create_connection(current_app.config["DATABASE_PATH"])
    return g.db


def close_db(e=None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def reset_postgres_schema() -> None:
    """Test helper: wipes the PostgreSQL schema so every test starts clean."""
    if not using_postgres():
        return
    with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as c:
        c.execute("DROP SCHEMA public CASCADE; CREATE SCHEMA public;")


def _column_exists(conn, table_name: str, column_name: str) -> bool:
    cols = conn.execute(f"PRAGMA table_info({table_name})").fetchall()
    return any(col["name"] == column_name for col in cols)


def run_safe_migrations(conn) -> None:
    """Upgrades older SQLite databases. The base schema now includes every column."""
    if isinstance(conn, PgConnection):
        return
    if not _column_exists(conn, "users", "avatar_id"):
        conn.execute("ALTER TABLE users ADD COLUMN avatar_id TEXT NOT NULL DEFAULT 'detective_1'")
    if not _column_exists(conn, "users", "current_streak"):
        conn.execute("ALTER TABLE users ADD COLUMN current_streak INTEGER NOT NULL DEFAULT 0")
    if not _column_exists(conn, "users", "longest_streak"):
        conn.execute("ALTER TABLE users ADD COLUMN longest_streak INTEGER NOT NULL DEFAULT 0")
    if not _column_exists(conn, "users", "last_active_date"):
        conn.execute("ALTER TABLE users ADD COLUMN last_active_date TEXT")


def init_schema(conn) -> None:
    if isinstance(conn, PgConnection):
        conn.executescript(_pg_schema())
        conn.commit()
        return
    conn.executescript(SCHEMA_SQL)
    run_safe_migrations(conn)
    conn.commit()

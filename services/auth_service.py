import re
import sqlite3
import time
from werkzeug.security import check_password_hash, generate_password_hash
from database import IntegrityError

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
USERNAME_REGEX = re.compile(r"^[A-Za-z0-9_]{3,24}$")

# In-memory login throttle tracker: key -> [failed_timestamps]
_FAILED_LOGINS: dict[str, list[float]] = {}


def log_activity(conn: sqlite3.Connection, user_id: int | None, action: str) -> None:
    conn.execute(
        "INSERT INTO activity_logs (user_id, action) VALUES (?, ?)",
        (user_id, action[:255]),
    )


def validate_registration(
    full_name: str,
    username: str,
    email: str,
    password: str,
    confirm_password: str,
) -> list[str]:
    errors = []
    if not full_name or len(full_name.strip()) < 2:
        errors.append("Full name must be at least 2 characters.")
    if not username or not USERNAME_REGEX.match(username.strip()):
        errors.append(
            "Username must be 3–24 characters (letters, numbers, underscores).")
    if not email or not EMAIL_REGEX.match(email.strip()):
        errors.append("Please provide a valid email address.")
    if not password or len(password) < 8:
        errors.append("Password must be at least 8 characters long.")
    elif not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        errors.append(
            "Password must include at least one letter and one number.")
    if password != confirm_password:
        errors.append("Passwords do not match.")
    return errors


def register_user(
    conn: sqlite3.Connection,
    full_name: str,
    username: str,
    email: str,
    password: str,
    role: str = "player",
) -> tuple[bool, str | int]:
    clean_name = full_name.strip()
    clean_user = username.strip()
    clean_email = email.strip().lower()
    pw_hash = generate_password_hash(password)

    try:
        cur = conn.execute(
            """
            INSERT INTO users (full_name, username, email, password_hash, role)
            VALUES (?, ?, ?, ?, ?)
            """,
            (clean_name, clean_user, clean_email, pw_hash, role),
        )
        user_id = cur.lastrowid
        log_activity(
            conn, user_id, f"Registered new {role} account ({clean_user})")
        conn.commit()
        return True, user_id
    except IntegrityError as exc:
        err_msg = str(exc).lower()
        if "username" in err_msg:
            return False, "That investigator codename (username) is already taken."
        if "email" in err_msg:
            return False, "An account with that email address already exists."
        return False, "Registration failed due to duplicate credentials."


def is_rate_limited(identifier: str, max_attempts: int = 5, window_sec: int = 300) -> bool:
    key = identifier.strip().lower()
    now = time.time()
    attempts = [t for t in _FAILED_LOGINS.get(key, []) if now - t < window_sec]
    _FAILED_LOGINS[key] = attempts
    return len(attempts) >= max_attempts


def record_failed_login(identifier: str) -> None:
    key = identifier.strip().lower()
    _FAILED_LOGINS.setdefault(key, []).append(time.time())


def clear_failed_logins(identifier: str) -> None:
    _FAILED_LOGINS.pop(identifier.strip().lower(), None)


def authenticate_user(
    conn: sqlite3.Connection, identifier: str, password: str, client_ip: str = ""
) -> tuple[dict | None, str | None]:
    clean_id = (identifier or "").strip()
    if not clean_id or not password:
        return None, "Please enter both your username/email and password."

    throttle_key = f"{client_ip}|{clean_id}"
    if is_rate_limited(throttle_key):
        return None, "Too many failed login attempts. Please wait 5 minutes before retrying."

    row = conn.execute(
        """
        SELECT user_id, full_name, username, email, password_hash, role, account_status, total_xp
        FROM users
        WHERE lower(username) = lower(?) OR lower(email) = lower(?)
        """,
        (clean_id, clean_id),
    ).fetchone()

    if not row or not check_password_hash(row["password_hash"], password):
        record_failed_login(throttle_key)
        return None, "Invalid credentials. Access to EnigmaVerse denied."

    if row["account_status"] != "active":
        return None, "This investigator account has been suspended by Headquarters."

    clear_failed_logins(throttle_key)
    conn.execute(
        "UPDATE users SET last_login = datetime('now') WHERE user_id = ?",
        (row["user_id"],),
    )
    log_activity(conn, row["user_id"], "Logged into Headquarters")
    conn.commit()
    return dict(row), None

from services.reflection_service import get_admin_reflection_analytics
import re
import json
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from blueprints.decorators import admin_required
from database import get_db
from services.auth_service import log_activity
from services.scoring_service import calculate_level
from services.validation_service import generate_salt, hash_answer

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/")
@admin_required
def overview():
    db = get_db()
    metrics = {
        "total_users": db.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"],
        "active_users": db.execute("SELECT COUNT(*) AS c FROM users WHERE account_status = 'active'").fetchone()["c"],
        "total_challenges": db.execute("SELECT COUNT(*) AS c FROM challenges").fetchone()["c"],
        "completed_missions": db.execute("SELECT COUNT(*) AS c FROM progress WHERE status = 'completed'").fetchone()["c"],
        "total_attempts": db.execute("SELECT COUNT(*) AS c FROM attempts").fetchone()["c"],
    }

    total_prog = db.execute(
        "SELECT COUNT(*) AS c FROM progress").fetchone()["c"]
    metrics["completion_rate"] = (
        round((metrics["completed_missions"] / total_prog) * 100, 1)
        if total_prog > 0
        else 0.0
    )

    popular_types = db.execute(
        """
        SELECT ch.puzzle_type, COUNT(a.attempt_id) AS attempt_count
        FROM challenges ch
        LEFT JOIN attempts a ON ch.challenge_id = a.challenge_id
        GROUP BY ch.puzzle_type
        ORDER BY attempt_count DESC LIMIT 6
        """
    ).fetchall()

    hardest_challenges = db.execute(
        """
        SELECT ch.title, ch.difficulty,
               COUNT(a.attempt_id) AS total_att,
               SUM(CASE WHEN a.is_correct = 1 THEN 1 ELSE 0 END) AS solved_att
        FROM challenges ch
        LEFT JOIN attempts a ON ch.challenge_id = a.challenge_id
        GROUP BY ch.challenge_id
        ORDER BY solved_att ASC, total_att DESC LIMIT 5
        """
    ).fetchall()

    recent_users = db.execute(
        "SELECT user_id, full_name, username, role, created_at FROM users ORDER BY user_id DESC LIMIT 5"
    ).fetchall()

    recent_logs = db.execute(
        """
        SELECT l.log_id, l.action, l.timestamp, u.username
        FROM activity_logs l
        LEFT JOIN users u ON l.user_id = u.user_id
        ORDER BY l.log_id DESC LIMIT 10
        """
    ).fetchall()

    return render_template(
        "admin/overview.html",
        metrics=metrics,
        popular_types=popular_types,
        hardest_challenges=hardest_challenges,
        recent_users=recent_users,
        recent_logs=recent_logs,
    )


@admin_bp.route("/users", methods=["GET", "POST"])
@admin_required
def users():
    db = get_db()
    if request.method == "POST":
        target_id = request.form.get("user_id", type=int)
        action = request.form.get("action")
        if target_id == session["user_id"]:
            flash(
                "Directors cannot suspend or demote their own active session.", "warning")
            return redirect(url_for("admin.users"))

        if action == "toggle_status":
            row = db.execute(
                "SELECT username, account_status FROM users WHERE user_id = ?", (
                    target_id,)
            ).fetchone()
            if row:
                new_status = "suspended" if row["account_status"] == "active" else "active"
                db.execute(
                    "UPDATE users SET account_status = ? WHERE user_id = ?", (
                        new_status, target_id)
                )
                log_activity(
                    db, session["user_id"], f"Changed {row['username']} status to {new_status}"
                )
                db.commit()
                flash(
                    f"Updated {row['username']} status to {new_status}.", "success")

        elif action == "toggle_role":
            row = db.execute(
                "SELECT username, role FROM users WHERE user_id = ?", (
                    target_id,)
            ).fetchone()
            if row:
                new_role = "admin" if row["role"] == "player" else "player"
                db.execute(
                    "UPDATE users SET role = ? WHERE user_id = ?", (
                        new_role, target_id)
                )
                log_activity(
                    db, session["user_id"], f"Changed {row['username']} role to {new_role}"
                )
                db.commit()
                flash(
                    f"Updated {row['username']} role to {new_role}.", "success")

        return redirect(url_for("admin.users"))

    search = request.args.get("q", "").strip()
    role_filter = request.args.get("role", "")
    query = """
        SELECT u.user_id, u.full_name, u.username, u.email, u.role, u.account_status,
               u.total_xp, u.created_at, u.last_login,
               (SELECT COUNT(*) FROM progress p WHERE p.user_id = u.user_id AND p.status = 'completed') AS solved_count
        FROM users u WHERE 1=1
    """
    params = []
    if search:
        query += " AND (u.username LIKE ? OR u.full_name LIKE ? OR u.email LIKE ?)"
        like = f"%{search}%"
        params.extend([like, like, like])
    if role_filter in ("player", "admin"):
        query += " AND u.role = ?"
        params.append(role_filter)
    query += " ORDER BY u.user_id ASC"

    rows = db.execute(query, params).fetchall()
    user_list = []
    for r in rows:
        d = dict(r)
        d["level"] = calculate_level(d["total_xp"])
        user_list.append(d)

    return render_template("admin/users.html", users=user_list, search=search, role_filter=role_filter)


@admin_bp.route("/challenges", methods=["GET", "POST"])
@admin_required
def challenges():
    db = get_db()

    if request.method == "POST":
        action = request.form.get("action")
        if action == "create":
            title = request.form.get("title", "").strip()
            description = request.form.get("description", "").strip()
            category_id = request.form.get("category_id", type=int)
            difficulty = request.form.get("difficulty", "Easy")
            puzzle_type = request.form.get("puzzle_type", "riddle").strip()
            prompt_text = request.form.get("prompt_text", "").strip()
            clue_text = request.form.get("clue_text", "").strip()
            plain_answer = request.form.get("answer", "").strip()
            aliases_raw = request.form.get("aliases", "").strip()
            base_xp = request.form.get("base_xp", type=int) or 50
            time_limit_sec = request.form.get("time_limit_sec", type=int) or 0
            hint1 = request.form.get("hint1", "").strip()
            hint2 = request.form.get("hint2", "").strip()
            hint3 = request.form.get("hint3", "").strip()

            if not title or not plain_answer or not category_id:
                flash("Title, Category, and Answer are required.", "danger")
                return redirect(url_for("admin.challenges"))

            salt = generate_salt()
            ans_hash = hash_answer(plain_answer, salt)
            alias_list = [a.strip()
                          for a in aliases_raw.split(",") if a.strip()]
            alias_hashes = [hash_answer(a, salt) for a in alias_list]

            payload = {
                "riddle": clue_text,
                "encoded": clue_text,
                "scrambled": " ".join(list(clue_text.replace(" ", "").upper())),
                "prompt": prompt_text or "Enter your answer:",
            }

            cur = db.execute(
                """
                INSERT INTO challenges (
                    category_id, title, description, difficulty, puzzle_type,
                    payload_json, answer_hash, salt, alias_hashes_json,
                    base_xp, time_limit_sec, is_active
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
                """,
                (
                    category_id,
                    title,
                    description,
                    difficulty,
                    puzzle_type,
                    json.dumps(payload),
                    ans_hash,
                    salt,
                    json.dumps(alias_hashes),
                    base_xp,
                    time_limit_sec,
                ),
            )
            cid = cur.lastrowid
            for idx, htxt in enumerate([hint1, hint2, hint3], start=1):
                if htxt:
                    db.execute(
                        "INSERT INTO hints (challenge_id, hint_order, hint_text) VALUES (?, ?, ?)",
                        (cid, idx, htxt),
                    )
            log_activity(db, session["user_id"],
                         f"Created challenge '{title}' (ID #{cid})")
            db.commit()
            flash(
                f"Challenge '{title}' created with salted answer hash.", "success")
            return redirect(url_for("admin.challenges"))

        if action == "toggle_active":
            cid = request.form.get("challenge_id", type=int)
            row = db.execute(
                "SELECT title, is_active FROM challenges WHERE challenge_id = ?", (
                    cid,)
            ).fetchone()
            if row:
                new_state = 0 if row["is_active"] == 1 else 1
                db.execute(
                    "UPDATE challenges SET is_active = ? WHERE challenge_id = ?", (
                        new_state, cid)
                )
                log_activity(
                    db, session["user_id"], f"Set challenge '{row['title']}' active={new_state}"
                )
                db.commit()
                flash(f"Updated '{row['title']}' visibility.", "success")
            return redirect(url_for("admin.challenges"))

        if action == "edit":
            cid = request.form.get("challenge_id", type=int)
            title = request.form.get("title", "").strip()
            description = request.form.get("description", "").strip()
            difficulty = request.form.get("difficulty", "Easy")
            base_xp = request.form.get("base_xp", type=int) or 50
            new_answer = request.form.get("answer", "").strip()

            db.execute(
                "UPDATE challenges SET title = ?, description = ?, difficulty = ?, base_xp = ? WHERE challenge_id = ?",
                (title, description, difficulty, base_xp, cid),
            )
            if new_answer:
                salt = generate_salt()
                ans_hash = hash_answer(new_answer, salt)
                db.execute(
                    "UPDATE challenges SET answer_hash = ?, salt = ? WHERE challenge_id = ?",
                    (ans_hash, salt, cid),
                )
            log_activity(db, session["user_id"],
                         f"Edited challenge ID #{cid} ('{title}')")
            db.commit()
            flash(f"Challenge '{title}' updated.", "success")
            return redirect(url_for("admin.challenges"))

    all_challenges = db.execute(
        """
        SELECT ch.challenge_id, ch.title, ch.description, ch.difficulty, ch.puzzle_type,
               ch.base_xp, ch.time_limit_sec, ch.stage_no, ch.is_active, cat.category_name
        FROM challenges ch
        JOIN categories cat ON ch.category_id = cat.category_id
        ORDER BY ch.challenge_id ASC
        """
    ).fetchall()
    categories = db.execute(
        "SELECT * FROM categories ORDER BY category_id ASC").fetchall()
    return render_template("admin/challenges.html", challenges=all_challenges, categories=categories)


@admin_bp.route("/hints", methods=["GET", "POST"])
@admin_required
def hints():
    db = get_db()
    if request.method == "POST":
        challenge_id = request.form.get("challenge_id", type=int)
        hint_order = request.form.get("hint_order", type=int)
        hint_text = request.form.get("hint_text", "").strip()
        if challenge_id and hint_order in (1, 2, 3) and hint_text:
            db.execute(
                """
                INSERT INTO hints (challenge_id, hint_order, hint_text)
                VALUES (?, ?, ?)
                ON CONFLICT(challenge_id, hint_order) DO UPDATE SET hint_text = excluded.hint_text
                """,
                (challenge_id, hint_order, hint_text),
            )
            log_activity(
                db, session["user_id"], f"Updated Hint #{hint_order} for Challenge #{challenge_id}"
            )
            db.commit()
            flash("Progressive hint saved.", "success")
        return redirect(url_for("admin.hints"))

    rows = db.execute(
        """
        SELECT ch.challenge_id, ch.title, h.hint_order, h.hint_text
        FROM challenges ch
        LEFT JOIN hints h ON ch.challenge_id = h.challenge_id
        ORDER BY ch.challenge_id ASC, h.hint_order ASC
        """
    ).fetchall()
    challenges_list = db.execute(
        "SELECT challenge_id, title FROM challenges ORDER BY challenge_id ASC"
    ).fetchall()
    return render_template("admin/hints.html", hint_rows=rows, challenges=challenges_list)


@admin_bp.route("/categories")
@admin_required
def categories():
    db = get_db()
    cats = db.execute(
        """
        SELECT cat.*, COUNT(ch.challenge_id) AS challenge_count
        FROM categories cat
        LEFT JOIN challenges ch ON cat.category_id = ch.category_id
        GROUP BY cat.category_id
        """
    ).fetchall()
    return render_template("admin/categories.html", categories=cats)


@admin_bp.route("/vaults")
@admin_required
def vaults():
    db = get_db()
    rooms = db.execute(
        """
        SELECT r.*,
               (SELECT COUNT(*) FROM challenges ch WHERE ch.room_id = r.room_id) AS stage_count,
               (SELECT COUNT(*) FROM room_completions rc WHERE rc.room_id = r.room_id) AS completion_count
        FROM rooms r
        """
    ).fetchall()
    return render_template("admin/vaults.html", rooms=rooms)


@admin_bp.route("/analytics")
@admin_required
def analytics():
    db = get_db()
    by_difficulty = db.execute(
        """
        SELECT ch.difficulty,
               COUNT(DISTINCT ch.challenge_id) AS challenge_count,
               COUNT(a.attempt_id) AS attempts,
               SUM(CASE WHEN a.is_correct = 1 THEN 1 ELSE 0 END) AS solves
        FROM challenges ch
        LEFT JOIN attempts a ON ch.challenge_id = a.challenge_id
        GROUP BY ch.difficulty
        """
    ).fetchall()

    by_category = db.execute(
        """
        SELECT cat.category_name,
               COUNT(DISTINCT ch.challenge_id) AS challenge_count,
               COUNT(a.attempt_id) AS attempts
        FROM categories cat
        LEFT JOIN challenges ch ON cat.category_id = ch.category_id
        LEFT JOIN attempts a ON ch.challenge_id = a.challenge_id
        GROUP BY cat.category_id
        """
    ).fetchall()

    return render_template(
        "admin/analytics.html",
        by_difficulty=[dict(r) for r in by_difficulty],
        by_category=[dict(r) for r in by_category],
    )


@admin_bp.route("/logs")
@admin_required
def logs():
    db = get_db()
    entries = db.execute(
        """
        SELECT l.log_id, l.action, l.timestamp, u.username, u.role
        FROM activity_logs l
        LEFT JOIN users u ON l.user_id = u.user_id
        ORDER BY l.log_id DESC LIMIT 100
        """
    ).fetchall()
    return render_template("admin/logs.html", logs=entries)


@admin_bp.route("/settings")
@admin_required
def settings():
    db = get_db()
    stats = {
        "total_categories": db.execute("SELECT COUNT(*) AS c FROM categories").fetchone()["c"],
        "total_achievements": db.execute("SELECT COUNT(*) AS c FROM achievements").fetchone()["c"],
        "total_hints": db.execute("SELECT COUNT(*) AS c FROM hints").fetchone()["c"],
    }
    return render_template("admin/settings.html", stats=stats)


# ... keep existing admin_bp routes above or below ...


@admin_bp.route("/programming")
@admin_required
def manage_programming():
    db = get_db()
    trials = db.execute(
        """
        SELECT pc.*,
               (SELECT COUNT(*) FROM programming_progress pp
                WHERE pp.prog_challenge_id = pc.prog_challenge_id AND pp.status = 'completed') AS solved_count
        FROM programming_challenges pc
        ORDER BY pc.prog_challenge_id ASC
        """
    ).fetchall()
    return render_template("admin/programming.html", trials=trials)


@admin_bp.route("/programming/create", methods=["POST"])
@admin_required
def create_programming_trial():
    db = get_db()
    title = request.form.get("title", "").strip()
    topic = request.form.get("topic", "").strip()
    difficulty = request.form.get("difficulty", "Easy").strip()
    function_name = request.form.get("function_name", "").strip()
    description = request.form.get("description", "").strip()
    starter_code = request.form.get("starter_code", "").strip()
    hint_text = request.form.get("hint_text", "").strip()
    raw_tests = request.form.get("test_cases_json", "").strip()

    try:
        base_xp = max(50, min(1000, int(request.form.get("base_xp", 120))))
    except ValueError:
        base_xp = 120

    if difficulty not in ("Easy", "Medium", "Hard"):
        difficulty = "Easy"

    if not (title and topic and function_name and description and starter_code and raw_tests):
        flash("All Code Lab fields including test cases JSON are required.", "danger")
        return redirect(url_for("admin.manage_programming"))

    try:
        parsed_tests = json.loads(raw_tests)
        if not isinstance(parsed_tests, list) or not parsed_tests:
            raise ValueError("Test cases must be a non-empty JSON list.")
    except Exception as exc:
        flash(f"Invalid test cases JSON: {exc}", "danger")
        return redirect(url_for("admin.manage_programming"))

    slug_base = re.sub(r"[^a-z0-9]+", "-", title.lower()
                       ).strip("-") or "custom-trial"
    slug = f"{slug_base}-{db.execute('SELECT COUNT(*) AS c FROM programming_challenges').fetchone()['c'] + 1}"

    db.execute(
        """
        INSERT INTO programming_challenges (
            slug, title, topic, difficulty, description, function_name,
            starter_code, hint_text, test_cases_json, base_xp
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (slug, title, topic, difficulty, description, function_name,
         starter_code, hint_text, json.dumps(parsed_tests), base_xp),
    )
    log_activity(db, session["user_id"],
                 f"Admin created Code Lab trial: '{title}'")
    db.commit()
    flash(f"Python Code Lab trial '{title}' published.", "success")
    return redirect(url_for("admin.manage_programming"))


@admin_bp.route("/programming/<int:prog_id>/toggle", methods=["POST"])
@admin_required
def toggle_programming_trial(prog_id: int):
    db = get_db()
    row = db.execute(
        "SELECT title, is_active FROM programming_challenges WHERE prog_challenge_id = ?",
        (prog_id,),
    ).fetchone()
    if row:
        new_state = 0 if row["is_active"] else 1
        db.execute(
            "UPDATE programming_challenges SET is_active = ? WHERE prog_challenge_id = ?",
            (new_state, prog_id),
        )
        log_activity(
            db,
            session["user_id"],
            f"Admin {'enabled' if new_state else 'disabled'} Code Lab trial '{row['title']}'",
        )
        db.commit()
        flash(f"Updated status for '{row['title']}'.", "info")
    return redirect(url_for("admin.manage_programming"))


@admin_bp.route("/reflections")
@admin_required
def reflection_analytics():
    db = get_db()
    analytics = get_admin_reflection_analytics(db)
    return render_template("admin/reflections.html", analytics=analytics)

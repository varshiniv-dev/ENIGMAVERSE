from flask import Blueprint, flash, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash
from blueprints.decorators import login_required
from database import get_db
from services.auth_service import log_activity
from services.reflection_service import (
    get_pending_reflections,
    get_user_reflections,
    update_reflection,
)
from services.scoring_service import calculate_level, get_rank_title
from services.story_service import (
    get_character_briefing,
    get_learning_journey_analytics,
    get_world_map_locations,
)

from services.feature_service import get_daily_puzzle
from services.omega_service import get_omega_chapter, get_omega_overview
from services.redacted_service import check_redacted_submission, get_redacted_overview
from services.scene_service import get_unresolved_leads
from services.showcase_service import get_showcase_data, get_showcase_document, submit_showcase_accusation
from services.terminal_service import execute_terminal_command

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def landing():
    db = get_db()
    cases = db.execute(
        "SELECT COUNT(*) AS c FROM challenges WHERE is_active = 1").fetchone()["c"]
    prog_cases = db.execute(
        "SELECT COUNT(*) AS c FROM programming_challenges WHERE is_active = 1").fetchone()["c"]
    solved = db.execute(
        "SELECT COUNT(*) AS c FROM progress WHERE status = 'completed'").fetchone()["c"]
    prog_solved = db.execute(
        "SELECT COUNT(*) AS c FROM programming_progress WHERE status = 'completed'").fetchone()["c"]

    stats = {
        "cases": cases + prog_cases,
        "agents": db.execute("SELECT COUNT(*) AS c FROM users WHERE role = 'player'").fetchone()["c"],
        "solved": solved + prog_solved,
    }
    return render_template("landing.html", stats=stats)


@main_bp.route("/offline")
def offline():
    return render_template("offline.html")


@main_bp.route("/dashboard")
@login_required
def dashboard():
    db = get_db()
    uid = session["user_id"]

    puz_completed = db.execute(
        "SELECT COUNT(*) AS c FROM progress WHERE user_id = ? AND status = 'completed'", (uid,)
    ).fetchone()["c"]
    prog_completed = db.execute(
        "SELECT COUNT(*) AS c FROM programming_progress WHERE user_id = ? AND status = 'completed'", (uid,)
    ).fetchone()["c"]
    completed_count = puz_completed + prog_completed

    puz_active = db.execute(
        "SELECT COUNT(*) AS c FROM challenges WHERE is_active = 1"
    ).fetchone()["c"]
    prog_active = db.execute(
        "SELECT COUNT(*) AS c FROM programming_challenges WHERE is_active = 1"
    ).fetchone()["c"]
    total_active = puz_active + prog_active

    active_cases = db.execute(
        """
        SELECT ch.challenge_id, ch.title, ch.difficulty, ch.puzzle_type, ch.base_xp,
               cat.category_name, p.started_at, p.attempts
        FROM progress p
        JOIN challenges ch ON p.challenge_id = ch.challenge_id
        JOIN categories cat ON ch.category_id = cat.category_id
        WHERE p.user_id = ? AND p.status = 'in_progress' AND ch.is_active = 1
        ORDER BY p.started_at DESC LIMIT 4
        """,
        (uid,),
    ).fetchall()

    daily_mission = get_daily_puzzle(db)

    recent_badges = db.execute(
        """
        SELECT a.name, a.description, ua.earned_at
        FROM user_achievements ua
        JOIN achievements a ON ua.achievement_id = a.achievement_id
        WHERE ua.user_id = ?
        ORDER BY ua.earned_at DESC LIMIT 4
        """,
        (uid,),
    ).fetchall()

    recent_activity = db.execute(
        """
        SELECT action, timestamp FROM activity_logs
        WHERE user_id = ? ORDER BY log_id DESC LIMIT 6
        """,
        (uid,),
    ).fetchall()

    guide = get_character_briefing("nyx")

    return render_template(
        "dashboard/index.html",
        completed_count=completed_count,
        total_active=total_active,
        active_cases=active_cases,
        daily_mission=daily_mission,
        leads=get_unresolved_leads(db, uid),
        recent_badges=recent_badges,
        recent_activity=recent_activity,
        guide=guide,
    )


@main_bp.route("/world-map")
@login_required
def world_map():
    db = get_db()
    uid = session["user_id"]
    locations = get_world_map_locations(db, uid)
    guide = get_character_briefing("nyx")
    return render_template("dashboard/world_map.html", locations=locations, guide=guide)


@main_bp.route("/omega")
@login_required
def omega_project():
    db = get_db()
    uid = session["user_id"]
    omega = get_omega_overview(db, uid)
    guide = get_character_briefing(
        "nyx",
        "Seven sealed files trace one buried truth. Clear each division trial to recover the next keyword in The Omega Project.",
    )
    return render_template("omega/index.html", omega=omega, guide=guide)


@main_bp.route("/omega/chapter/<int:chapter_no>")
@login_required
def omega_chapter(chapter_no: int):
    db = get_db()
    uid = session["user_id"]
    data = get_omega_chapter(db, uid, chapter_no)
    if not data:
        flash("That Omega chapter file does not exist.", "warning")
        return redirect(url_for("main.omega_project"))
    return render_template(
        "omega/chapter.html",
        chapter=data["chapter"],
        prev_no=data["prev_no"],
        next_no=data["next_no"],
        omega=data["overview"],
    )


@main_bp.route("/terminal")
@login_required
def secret_terminal():
    return render_template("omega/terminal.html")


@main_bp.route("/api/terminal/exec", methods=["POST"])
@login_required
def secret_terminal_exec():
    db = get_db()
    uid = session["user_id"]
    user = db.execute(
        "SELECT user_id, username, role, total_xp FROM users WHERE user_id = ?",
        (uid,),
    ).fetchone()
    if not user:
        return jsonify({"error": "Session invalid."}), 401
    body = request.get_json(silent=True) or {}
    output, tone = execute_terminal_command(db, dict(user), str(body.get("command", "")))
    return jsonify({"output": output, "tone": tone})


@main_bp.route("/redacted")
@login_required
def redacted_files():
    db = get_db()
    data = get_redacted_overview(db, session["user_id"])
    return render_template("omega/redacted.html", data=data)


@main_bp.route("/api/redacted/<file_id>/submit", methods=["POST"])
@login_required
def redacted_submit(file_id: str):
    db = get_db()
    body = request.get_json(silent=True) or {}
    ok, data = check_redacted_submission(db, session["user_id"], file_id, body.get("guesses") or {})
    return jsonify(data), (200 if ok else 404)


@main_bp.route("/showcase")
@login_required
def showcase_case():
    db = get_db()
    data = get_showcase_data(db, session["user_id"])
    return render_template("showcase/index.html", showcase=data)


@main_bp.route("/showcase/doc/<doc_id>")
@login_required
def showcase_document(doc_id: str):
    db = get_db()
    doc = get_showcase_document(db, session["user_id"], doc_id)
    if not doc:
        flash("That document reference was not found.", "warning")
        return redirect(url_for("main.showcase_case"))
    data = get_showcase_data(db, session["user_id"])
    return render_template("showcase/document.html", doc=doc, meta=data["meta"])


@main_bp.route("/api/showcase/accuse", methods=["POST"])
@login_required
def showcase_accuse():
    db = get_db()
    body = request.get_json(silent=True) or {}
    ok, data = submit_showcase_accusation(
        db,
        session["user_id"],
        str(body.get("suspect", "")),
        list(body.get("evidence") or []),
    )
    return jsonify(data), (200 if ok else 400)


@main_bp.route("/learning-journey")
@login_required
def learning_journey():
    db = get_db()
    uid = session["user_id"]
    analytics = get_learning_journey_analytics(db, uid)
    guide = get_character_briefing("archivist")
    return render_template("dashboard/learning_journey.html", analytics=analytics, guide=guide)


@main_bp.route("/case-files")
@login_required
def case_files():
    db = get_db()
    uid = session["user_id"]
    records = db.execute(
        """
        SELECT ch.challenge_id, ch.title, ch.difficulty, ch.puzzle_type, ch.base_xp,
               cat.category_name, p.status, p.started_at, p.completed_at,
               p.hints_used, p.attempts, p.score_awarded
        FROM progress p
        JOIN challenges ch ON p.challenge_id = ch.challenge_id
        JOIN categories cat ON ch.category_id = cat.category_id
        WHERE p.user_id = ?
        ORDER BY p.status ASC, p.completed_at DESC, p.started_at DESC
        """,
        (uid,),
    ).fetchall()
    return render_template("dashboard/case_files.html", records=records)


@main_bp.route("/achievements")
@login_required
def achievements():
    db = get_db()
    uid = session["user_id"]
    all_badges = db.execute(
        """
        SELECT a.*, ua.earned_at
        FROM achievements a
        LEFT JOIN user_achievements ua
          ON a.achievement_id = ua.achievement_id AND ua.user_id = ?
        ORDER BY ua.earned_at IS NULL, a.achievement_id ASC
        """,
        (uid,),
    ).fetchall()
    guide = get_character_briefing("archivist")
    return render_template("dashboard/achievements.html", badges=all_badges, guide=guide)


@main_bp.route("/leaderboard")
@login_required
def leaderboard():
    db = get_db()
    rows = db.execute(
        """
        SELECT u.user_id, u.username, u.total_xp,
               (
                   (SELECT COUNT(*) FROM progress p WHERE p.user_id = u.user_id AND p.status = 'completed') +
                   (SELECT COUNT(*) FROM programming_progress pp WHERE pp.user_id = u.user_id AND pp.status = 'completed')
               ) AS solved_count,
               (SELECT COUNT(*) FROM user_achievements ua WHERE ua.user_id = u.user_id) AS badge_count
        FROM users u
        WHERE u.role = 'player' AND u.account_status = 'active'
        ORDER BY u.total_xp DESC, solved_count DESC, u.created_at ASC
        LIMIT 50
        """
    ).fetchall()

    ranked = []
    for idx, r in enumerate(rows, start=1):
        lvl = calculate_level(r["total_xp"])
        ranked.append(
            {
                "rank": idx,
                "username": r["username"],
                "level": lvl,
                "rank_title": get_rank_title(lvl),
                "total_xp": r["total_xp"],
                "solved_count": r["solved_count"],
                "badge_count": r["badge_count"],
            }
        )
    return render_template("dashboard/leaderboard.html", rankings=ranked)


@main_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    db = get_db()
    uid = session["user_id"]

    if request.method == "POST":
        action = request.form.get("action")
        if action == "update_profile":
            new_name = request.form.get("full_name", "").strip()
            if len(new_name) < 2:
                flash("Full name must be at least 2 characters.", "danger")
            else:
                db.execute(
                    "UPDATE users SET full_name = ? WHERE user_id = ?", (
                        new_name, uid)
                )
                log_activity(db, uid, "Updated investigator dossier name")
                db.commit()
                flash("Investigator profile updated.", "success")
            return redirect(url_for("main.profile"))

        if action == "delete_account":
            confirm_pw = request.form.get("confirm_password", "")
            user_row = db.execute(
                "SELECT password_hash FROM users WHERE user_id = ?", (uid,)
            ).fetchone()
            if not user_row or not check_password_hash(user_row["password_hash"], confirm_pw):
                flash("Incorrect password. Account deletion aborted.", "danger")
                return redirect(url_for("main.profile"))
            db.execute("DELETE FROM users WHERE user_id = ?", (uid,))
            db.commit()
            session.clear()
            flash(
                "Your investigator dossier and associated records have been purged.", "info"
            )
            return redirect(url_for("main.landing"))

    solved_cases = db.execute(
        """
        SELECT COUNT(*) AS c FROM progress p
        JOIN challenges ch ON p.challenge_id = ch.challenge_id
        JOIN categories cat ON ch.category_id = cat.category_id
        WHERE p.user_id = ? AND p.status = 'completed' AND cat.category_name = 'Investigation Mode'
        """,
        (uid,),
    ).fetchone()["c"]

    solved_puzzles = db.execute(
        """
        SELECT COUNT(*) AS c FROM progress p
        JOIN challenges ch ON p.challenge_id = ch.challenge_id
        JOIN categories cat ON ch.category_id = cat.category_id
        WHERE p.user_id = ? AND p.status = 'completed' AND cat.category_name != 'Investigation Mode'
        """,
        (uid,),
    ).fetchone()["c"]

    solved_programming = db.execute(
        "SELECT COUNT(*) AS c FROM programming_progress WHERE user_id = ? AND status = 'completed'",
        (uid,),
    ).fetchone()["c"]

    badges = db.execute(
        """
        SELECT a.name, a.description, ua.earned_at FROM user_achievements ua
        JOIN achievements a ON ua.achievement_id = a.achievement_id
        WHERE ua.user_id = ? ORDER BY ua.earned_at DESC
        """,
        (uid,),
    ).fetchall()

    reflections = get_user_reflections(db, uid)
    pending_reflections = get_pending_reflections(db, uid)
    guide = get_character_briefing("archivist")

    return render_template(
        "profile/index.html",
        solved_cases=solved_cases,
        solved_puzzles=solved_puzzles,
        solved_programming=solved_programming,
        badges=badges,
        reflections=reflections,
        pending_reflections=pending_reflections,
        guide=guide,
    )


@main_bp.route("/profile/reflections")
@login_required
def reflections_archive():
    db = get_db()
    uid = session["user_id"]
    reflections = get_user_reflections(db, uid)
    pending = get_pending_reflections(db, uid)
    return render_template(
        "profile/reflections.html",
        reflections=reflections,
        pending_reflections=pending,
    )


@main_bp.route("/profile/reflections/<int:reflection_id>/edit", methods=["POST"])
@login_required
def edit_reflection(reflection_id: int):
    db = get_db()
    uid = session["user_id"]
    payload = request.get_json(
        silent=True) if request.is_json else request.form.to_dict()

    success, message, updated = update_reflection(
        db=db,
        reflection_id=reflection_id,
        user_id=uid,
        form_data=payload or {},
    )

    if request.is_json:
        code = 200 if success else (403 if "Unauthorized" in message else 400)
        return jsonify({"ok": success, "success": success, "message": message, "reflection": updated}), code

    flash(message, "success" if success else "danger")
    return redirect(url_for("main.reflections_archive"))


@main_bp.route("/settings")
@login_required
def settings():
    return render_template("profile/settings.html")


@main_bp.route("/certificate")
@login_required
def certificate():
    db = get_db()
    uid = session["user_id"]
    cases = db.execute(
        "SELECT COUNT(*) AS c FROM progress WHERE user_id = ? AND status = 'completed'",
        (uid,),
    ).fetchone()["c"]
    prog = db.execute(
        "SELECT COUNT(*) AS c FROM programming_progress WHERE user_id = ? AND status = 'completed'",
        (uid,),
    ).fetchone()["c"]
    omega = get_omega_overview(db, uid)
    return render_template(
        "profile/certificate.html",
        stats={
            "cases": cases,
            "prog": prog,
            "omega": omega["completed"],
            "omega_total": omega["total"],
        },
    )


@main_bp.route("/hidden-archive")
@login_required
def hidden_archive():
    """The second world. Each area opens from saved progress, not from anything the browser sends."""
    from services.hidden_world import world_status
    links = {
        "archive": ("Open the Glasshouse case", "investigations"),
        "lab": ("Open The Captain's Ledger", "vault"),
        "corridor": ("Open the Omega Project", "omega"),
    }
    hints = {
        "archive": "Unseal The Lost Pirate Vault to open this area.",
        "lab": "Unseal The Captain's Ledger to open this area.",
        "corridor": "Solve Case #08, The Glasshouse Archive, to open this area.",
    }
    areas = []
    for area in world_status(get_db(), session["user_id"]):
        label, target = links[area["key"]]
        areas.append({**area, "link_label": label, "link_target": target, "hint": hints[area["key"]]})
    unlocked = sum(1 for a in areas if a["unlocked"])
    return render_template("dashboard/hidden_archive.html", areas=areas, unlocked=unlocked)

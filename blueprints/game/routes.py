import json
from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, session, url_for
from blueprints.decorators import login_required
from database import get_db
from services.challenge_service import (
    get_safe_challenge_payload,
    is_challenge_unlocked,
    start_or_get_progress,
    submit_challenge_answer,
    submit_vault_master_code,
)
from services.code_runner_service import evaluate_and_submit_code, save_code_draft
from services.hint_service import request_next_hint
from services.reflection_service import (
    create_challenge_reflection,
    create_programming_reflection,
    get_reflection_for_challenge,
    get_reflection_for_programming,
)
from services.story_service import get_character_briefing

from services.feature_service import get_technique_note, is_bookmarked, get_note
from services.evidence_board import get_board
from services.puzzle_series import series_unlocked
from services.puzzle_sets import puzzle_sequence
from services.doc_highlights import get_highlights

game_bp = Blueprint("game", __name__)


@game_bp.route("/investigations")
@login_required
def investigations():
    db = get_db()
    uid = session["user_id"]
    cases = db.execute(
        """
        SELECT ch.challenge_id, ch.title, ch.description, ch.difficulty, ch.base_xp,
               ch.payload_json, p.status, p.score_awarded
        FROM challenges ch
        JOIN categories cat ON ch.category_id = cat.category_id
        LEFT JOIN progress p ON ch.challenge_id = p.challenge_id AND p.user_id = ?
        WHERE cat.category_name = 'Investigation Mode' AND ch.is_active = 1
        ORDER BY ch.challenge_id ASC
        """,
        (uid,),
    ).fetchall()

    parsed_cases = []
    for c in cases:
        d = dict(c)
        payload = json.loads(d["payload_json"])
        d["case_code"] = payload.get("case_code", f"CASE-{d['challenge_id']}")
        d["suspect_count"] = len(payload.get("suspects", []))
        d["evidence_count"] = len(payload.get("evidence", []))
        parsed_cases.append(d)

    guide = get_character_briefing("raven")
    return render_template("investigation/list.html", cases=parsed_cases, guide=guide)


@game_bp.route("/puzzles")
@login_required
def puzzles():
    db = get_db()
    uid = session["user_id"]
    difficulty_filter = request.args.get("difficulty", "")
    type_filter = request.args.get("type", "")

    query = """
        SELECT ch.challenge_id, ch.title, ch.description, ch.difficulty, ch.puzzle_type,
               ch.base_xp, ch.time_limit_sec, p.status, p.score_awarded
        FROM challenges ch
        JOIN categories cat ON ch.category_id = cat.category_id
        LEFT JOIN progress p ON ch.challenge_id = p.challenge_id AND p.user_id = ?
        WHERE cat.category_name = 'Puzzle Dimension' AND ch.is_active = 1
          AND ch.payload_json NOT LIKE '%"series"%'
    """
    params = [uid]
    if difficulty_filter in ("Easy", "Medium", "Hard"):
        query += " AND ch.difficulty = ?"
        params.append(difficulty_filter)
    if type_filter:
        query += " AND ch.puzzle_type = ?"
        params.append(type_filter)
    query += " ORDER BY ch.challenge_id ASC"

    items = db.execute(query, params).fetchall()
    guide = get_character_briefing("cipher")
    return render_template(
        "puzzles/list.html",
        puzzles=items,
        difficulty_filter=difficulty_filter,
        type_filter=type_filter,
        guide=guide,
    )


@game_bp.route("/challenge/<int:challenge_id>")
@login_required
def play_challenge(challenge_id: int):
    db = get_db()
    uid = session["user_id"]
    ch = db.execute(
        """
        SELECT ch.*, cat.category_name
        FROM challenges ch
        JOIN categories cat ON ch.category_id = cat.category_id
        WHERE ch.challenge_id = ? AND ch.is_active = 1
        """,
        (challenge_id,),
    ).fetchone()
    if not ch:
        abort(404)

    if not is_challenge_unlocked(db, uid, ch):
        abort(403)
    if not series_unlocked(db, uid, ch):
        abort(403)

    prog = start_or_get_progress(db, uid, challenge_id)
    safe_challenge = get_safe_challenge_payload(ch)
    safe_challenge["category_name"] = ch["category_name"]

    unlocked_hints = db.execute(
        """
        SELECT hint_order, hint_text FROM hints
        WHERE challenge_id = ? AND hint_order <= ?
        ORDER BY hint_order ASC
        """,
        (challenge_id, prog["hints_used"]),
    ).fetchall()

    solved_vault_digit = None
    if prog["status"] == "completed":
        raw_p = json.loads(ch["payload_json"])
        solved_vault_digit = raw_p.get("vault_digit")

    existing_reflection = get_reflection_for_challenge(db, uid, challenge_id)

    is_case = ch["puzzle_type"] == "detective_case"
    template = "investigation/workspace.html" if is_case else "puzzles/workspace.html"
    guide = get_character_briefing("raven" if is_case else "cipher")

    return render_template(
        template,
        challenge=safe_challenge,
        progress=prog,
        unlocked_hints=[dict(h) for h in unlocked_hints],
        solved_vault_digit=solved_vault_digit,
        existing_reflection=existing_reflection,
        guide=guide,
        technique=get_technique_note(ch["puzzle_type"]) if prog["status"] == "completed" else None,
        bookmarked=is_bookmarked(db, uid, challenge_id),
        note=get_note(db, uid, challenge_id),
        board_state=get_board(db, uid, challenge_id),
        sequence=puzzle_sequence(db, uid, challenge_id),
        highlights=get_highlights(db, uid, challenge_id),
    )


@game_bp.route("/vault")
@login_required
def vault():
    db = get_db()
    uid = session["user_id"]
    rooms = db.execute(
        "SELECT * FROM rooms WHERE is_active = 1 ORDER BY room_id ASC"
    ).fetchall()

    from services.challenge_service import room_unlocked
    vault_data = []
    for r in rooms:
        if not room_unlocked(db, uid, r["room_id"]):
            vault_data.append({"room": dict(r), "stages": [], "all_stages_solved": False,
                               "is_unsealed": False, "locked": True})
            continue
        stages = db.execute(
            """
            SELECT ch.challenge_id, ch.stage_no, ch.title, ch.difficulty, ch.base_xp,
                   ch.payload_json, p.status
            FROM challenges ch
            LEFT JOIN progress p ON ch.challenge_id = p.challenge_id AND p.user_id = ?
            WHERE ch.room_id = ? AND ch.is_active = 1
            ORDER BY ch.stage_no ASC
            """,
            (uid, r["room_id"]),
        ).fetchall()

        stage_list = []
        all_solved = True
        for idx, s in enumerate(stages):
            is_solved = s["status"] == "completed"
            if not is_solved:
                all_solved = False
            unlocked = idx == 0 or stage_list[idx - 1]["is_solved"]
            digit = None
            if is_solved:
                digit = json.loads(s["payload_json"]).get("vault_digit")
            stage_list.append(
                {
                    "challenge_id": s["challenge_id"],
                    "stage_no": s["stage_no"],
                    "title": s["title"],
                    "difficulty": s["difficulty"],
                    "base_xp": s["base_xp"],
                    "is_solved": is_solved,
                    "unlocked": unlocked,
                    "vault_digit": digit,
                }
            )

        completion = db.execute(
            "SELECT * FROM room_completions WHERE user_id = ? AND room_id = ?",
            (uid, r["room_id"]),
        ).fetchone()

        vault_data.append(
            {
                "room": dict(r),
                "stages": stage_list,
                "all_stages_solved": all_solved and len(stage_list) > 0,
                "is_unsealed": completion is not None,
                "locked": False,
            }
        )

    guide = get_character_briefing(
        "nyx",
        "Each stage inside the Secret Vault yields one cipher digit. Clear all four stages in sequence to unseal the master lock.",
    )
    return render_template("vault/index.html", vaults=vault_data, guide=guide)


@game_bp.route("/programming")
@login_required
def programming_list():
    db = get_db()
    uid = session["user_id"]
    difficulty_filter = request.args.get("difficulty", "")
    topic_filter = request.args.get("topic", "")

    query = """
        SELECT pc.*, pp.status, pp.score_awarded, pp.attempts
        FROM programming_challenges pc
        LEFT JOIN programming_progress pp
               ON pc.prog_challenge_id = pp.prog_challenge_id AND pp.user_id = ?
        WHERE pc.is_active = 1
    """
    params = [uid]
    if difficulty_filter in ("Easy", "Medium", "Hard"):
        query += " AND pc.difficulty = ?"
        params.append(difficulty_filter)
    if topic_filter:
        query += " AND pc.topic = ?"
        params.append(topic_filter)
    query += " ORDER BY pc.prog_challenge_id ASC"

    trials = db.execute(query, params).fetchall()
    topics = [
        r["topic"]
        for r in db.execute(
            "SELECT topic FROM programming_challenges WHERE is_active = 1 GROUP BY topic ORDER BY MIN(prog_challenge_id) ASC"
        ).fetchall()
    ]
    guide = get_character_briefing("byte")
    return render_template(
        "programming/list.html",
        trials=trials,
        topics=topics,
        difficulty_filter=difficulty_filter,
        topic_filter=topic_filter,
        guide=guide,
    )


@game_bp.route("/programming/<slug>")
@login_required
def programming_workspace(slug: str):
    db = get_db()
    uid = session["user_id"]
    trial = db.execute(
        "SELECT * FROM programming_challenges WHERE slug = ? AND is_active = 1",
        (slug,),
    ).fetchone()
    if not trial:
        abort(404)

    prog = db.execute(
        "SELECT * FROM programming_progress WHERE user_id = ? AND prog_challenge_id = ?",
        (uid, trial["prog_challenge_id"]),
    ).fetchone()

    sample_tests = [
        tc for tc in json.loads(trial["test_cases_json"]) if not tc.get("hidden", False)
    ]
    current_code = prog["saved_code"] if prog else trial["starter_code"]
    existing_reflection = get_reflection_for_programming(
        db, uid, trial["prog_challenge_id"]
    )
    guide = get_character_briefing(
        "byte",
        f"Module loaded: {trial['topic']}. Implement `{trial['function_name']}()` cleanly and verify both sample and hidden edge cases.",
    )

    return render_template(
        "programming/workspace.html",
        trial=dict(trial),
        progress=dict(prog) if prog else None,
        sample_tests=sample_tests,
        current_code=current_code,
        existing_reflection=existing_reflection,
        guide=guide,
    )


@game_bp.route("/api/programming/<int:prog_id>/run", methods=["POST"])
@login_required
def api_programming_run(prog_id: int):
    data = request.get_json(silent=True) or {}
    code = data.get("code", "")
    dry_run = bool(data.get("dry_run", False))
    db = get_db()
    status_code, result = evaluate_and_submit_code(
        db, session["user_id"], prog_id, code, dry_run=dry_run
    )
    return jsonify(result), status_code


@game_bp.route("/api/programming/<int:prog_id>/save", methods=["POST"])
@login_required
def api_programming_save(prog_id: int):
    data = request.get_json(silent=True) or {}
    code = data.get("code", "")
    db = get_db()
    ok, msg = save_code_draft(db, session["user_id"], prog_id, code)
    return jsonify({"ok": ok, "message": msg}), (200 if ok else 400)


@game_bp.route("/programming/<int:prog_id>/reflect", methods=["POST"])
@login_required
def submit_programming_reflection(prog_id: int):
    db = get_db()
    uid = session["user_id"]
    payload = request.get_json(
        silent=True) if request.is_json else request.form.to_dict()

    success, message, reflection = create_programming_reflection(
        db=db,
        user_id=uid,
        prog_challenge_id=prog_id,
        form_data=payload or {},
    )

    if request.is_json:
        return (
            jsonify({"ok": success, "success": success,
                    "message": message, "reflection": reflection}),
            200 if success else 400,
        )

    flash(message, "success" if success else "warning")
    return redirect(request.referrer or url_for("main.reflections_archive"))


@game_bp.route("/api/challenges/<int:challenge_id>/submit", methods=["POST"])
@login_required
def api_submit_answer(challenge_id: int):
    data = request.get_json(silent=True) or {}
    submitted_answer = data.get("answer", "")
    db = get_db()
    status_code, result = submit_challenge_answer(
        db, session["user_id"], challenge_id, submitted_answer
    )
    return jsonify(result), status_code


@game_bp.route("/api/challenges/<int:challenge_id>/hint", methods=["POST"])
@login_required
def api_request_hint(challenge_id: int):
    db = get_db()
    ok, result = request_next_hint(db, session["user_id"], challenge_id)
    return jsonify({"ok": ok, **result}), (200 if ok else 400)


@game_bp.route("/api/vault/<int:room_id>/unlock", methods=["POST"])
@login_required
def api_unlock_vault(room_id: int):
    data = request.get_json(silent=True) or {}
    code = data.get("code", "")
    db = get_db()
    status_code, result = submit_vault_master_code(
        db, session["user_id"], room_id, code
    )
    return jsonify(result), status_code


@game_bp.route("/challenge/<int:challenge_id>/reflect", methods=["POST"])
@login_required
def submit_reflection(challenge_id: int):
    db = get_db()
    uid = session["user_id"]
    payload = request.get_json(
        silent=True) if request.is_json else request.form.to_dict()

    success, message, reflection = create_challenge_reflection(
        db=db,
        user_id=uid,
        challenge_id=challenge_id,
        form_data=payload or {},
    )

    if request.is_json:
        return (
            jsonify({"ok": success, "success": success,
                    "message": message, "reflection": reflection}),
            200 if success else 400,
        )

    flash(message, "success" if success else "warning")
    return redirect(request.referrer or url_for("main.reflections_archive"))

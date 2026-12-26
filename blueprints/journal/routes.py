from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for
from blueprints.decorators import login_required
from database import get_db
from services.feature_service import get_journal, save_note, toggle_bookmark

journal_bp = Blueprint("journal", __name__)


def _challenge_exists(db, challenge_id: int) -> bool:
    return db.execute(
        "SELECT 1 FROM challenges WHERE challenge_id = ? AND is_active = 1",
        (challenge_id,),
    ).fetchone() is not None


@journal_bp.route("/challenge/<int:challenge_id>/bookmark", methods=["POST"])
@login_required
def bookmark(challenge_id: int):
    db = get_db()
    if not _challenge_exists(db, challenge_id):
        abort(404)
    saved = toggle_bookmark(db, session["user_id"], challenge_id)
    flash("Saved to your field journal." if saved else "Removed from your field journal.", "info")
    return redirect(url_for("game.play_challenge", challenge_id=challenge_id))


@journal_bp.route("/challenge/<int:challenge_id>/note", methods=["POST"])
@login_required
def note(challenge_id: int):
    db = get_db()
    if not _challenge_exists(db, challenge_id):
        abort(404)
    ok, msg = save_note(db, session["user_id"], challenge_id, request.form.get("note", ""))
    flash(msg, "success" if ok else "danger")
    return redirect(url_for("game.play_challenge", challenge_id=challenge_id))


@journal_bp.route("/journal")
@login_required
def index():
    db = get_db()
    data = get_journal(db, session["user_id"])
    return render_template("journal/index.html", journal=data)

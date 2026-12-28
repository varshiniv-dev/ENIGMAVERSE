from flask import Blueprint, jsonify, request, session
from blueprints.decorators import login_required
from database import get_db
from services.doc_highlights import add_highlight, remove_highlight
from services.evidence_board import add_link, clear_board, get_board, remove_link, set_pin

board_bp = Blueprint("board", __name__)


def _body() -> dict:
    return request.get_json(silent=True) or {}


@board_bp.route("/api/challenges/<int:challenge_id>/board", methods=["GET"])
@login_required
def state(challenge_id: int):
    return jsonify(get_board(get_db(), session["user_id"], challenge_id))


@board_bp.route("/api/challenges/<int:challenge_id>/board/pin", methods=["POST"])
@login_required
def pin(challenge_id: int):
    body = _body()
    ok, data = set_pin(get_db(), session["user_id"], challenge_id,
                       str(body.get("evidence", "")), bool(body.get("pinned", True)))
    return jsonify(data), (200 if ok else 400)


@board_bp.route("/api/challenges/<int:challenge_id>/board/link", methods=["POST"])
@login_required
def link(challenge_id: int):
    body = _body()
    ok, data = add_link(get_db(), session["user_id"], challenge_id,
                        str(body.get("a", "")), str(body.get("b", "")))
    return jsonify(data), (200 if ok else 400)


@board_bp.route("/api/challenges/<int:challenge_id>/board/unlink", methods=["POST"])
@login_required
def unlink(challenge_id: int):
    body = _body()
    ok, data = remove_link(get_db(), session["user_id"], challenge_id,
                           str(body.get("a", "")), str(body.get("b", "")))
    return jsonify(data), (200 if ok else 400)


@board_bp.route("/api/challenges/<int:challenge_id>/board/clear", methods=["POST"])
@login_required
def clear(challenge_id: int):
    ok, data = clear_board(get_db(), session["user_id"], challenge_id)
    return jsonify(data), 200


@board_bp.route("/api/challenges/<int:challenge_id>/highlights/add", methods=["POST"])
@login_required
def highlight_add(challenge_id: int):
    body = _body()
    ok, data = add_highlight(get_db(), session["user_id"], challenge_id,
                             str(body.get("evidence", "")), str(body.get("phrase", "")))
    return jsonify(data), (200 if ok else 400)


@board_bp.route("/api/challenges/<int:challenge_id>/highlights/remove", methods=["POST"])
@login_required
def highlight_remove(challenge_id: int):
    body = _body()
    ok, data = remove_highlight(get_db(), session["user_id"], challenge_id,
                                str(body.get("evidence", "")), str(body.get("phrase", "")))
    return jsonify(data), (200 if ok else 400)

from flask import Blueprint, jsonify, render_template, request, session
from blueprints.decorators import login_required
from database import get_db
from services.scene_service import SCENE_ID, deduce, get_state, inspect, resolve_scene, reveal_next_hint, talk

scene_bp = Blueprint("scene", __name__)


def _body() -> dict:
    return request.get_json(silent=True) or {}


def _scene_id_from(source: dict) -> str:
    return str(source.get("scene") or SCENE_ID)


@scene_bp.route("/scene/walkthrough")
@login_required
def walkthrough():
    state = get_state(get_db(), session["user_id"], SCENE_ID)
    return render_template("scene/walkthrough.html", state=state, scene_id=SCENE_ID, is_generated=False)


@scene_bp.route("/api/scene/state")
@login_required
def api_state():
    scene_id = _scene_id_from(request.args)
    if resolve_scene(scene_id) is None:
        return jsonify({"ok": False, "error": "Unknown scene."}), 400
    return jsonify(get_state(get_db(), session["user_id"], scene_id))


@scene_bp.route("/api/scene/inspect", methods=["POST"])
@login_required
def api_inspect():
    body = _body()
    ok, data = inspect(get_db(), session["user_id"], str(body.get("hotspot", "")), _scene_id_from(body))
    return jsonify(data), (200 if ok else 400)


@scene_bp.route("/api/scene/talk", methods=["POST"])
@login_required
def api_talk():
    body = _body()
    ok, data = talk(get_db(), session["user_id"], str(body.get("character", "")),
                    str(body.get("option", "")), _scene_id_from(body))
    return jsonify(data), (200 if ok else 400)


@scene_bp.route("/api/scene/deduce", methods=["POST"])
@login_required
def api_deduce():
    body = _body()
    ok, data = deduce(get_db(), session["user_id"], str(body.get("suspect", "")), _scene_id_from(body))
    return jsonify(data), (200 if ok else 400)


@scene_bp.route("/api/scene/hint", methods=["POST"])
@login_required
def api_hint():
    ok, data = reveal_next_hint(get_db(), session["user_id"], _scene_id_from(_body()))
    return jsonify(data), (200 if ok else 400)

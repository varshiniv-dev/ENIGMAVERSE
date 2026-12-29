import os

from flask import Blueprint, jsonify, request, session
from flask_wtf.csrf import generate_csrf

from blueprints.decorators import login_required
from database import get_db

pwa_bp = Blueprint("pwa", __name__)


@pwa_bp.route("/api/csrf-token")
@login_required
def csrf_token():
    """Lets the service worker send saved answers again with a valid security token."""
    return jsonify({"token": generate_csrf()})


@pwa_bp.route("/api/push/key")
def push_key():
    """The public key used to subscribe to notifications. Empty until VAPID_PUBLIC_KEY is set."""
    return jsonify({"key": os.environ.get("VAPID_PUBLIC_KEY") or None})


def _valid_endpoint(endpoint: str) -> bool:
    return isinstance(endpoint, str) and endpoint.startswith("https://") and len(endpoint) <= 1024


@pwa_bp.route("/api/push/subscribe", methods=["POST"])
@login_required
def push_subscribe():
    body = request.get_json(silent=True) or {}
    endpoint = body.get("endpoint", "")
    keys = body.get("keys") or {}
    p256dh, auth = keys.get("p256dh", ""), keys.get("auth", "")
    if not _valid_endpoint(endpoint) or not (10 <= len(p256dh) <= 200) or not (5 <= len(auth) <= 100):
        return jsonify({"ok": False, "error": "That notification subscription is not valid."}), 400
    db = get_db()
    db.execute(
        """
        INSERT INTO push_subscriptions (endpoint, user_id, p256dh, auth)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(endpoint) DO UPDATE SET user_id = excluded.user_id,
            p256dh = excluded.p256dh, auth = excluded.auth
        """,
        (endpoint, session["user_id"], p256dh, auth),
    )
    db.commit()
    return jsonify({"ok": True, "message": "Notifications are on for this device."})


@pwa_bp.route("/api/push/unsubscribe", methods=["POST"])
@login_required
def push_unsubscribe():
    endpoint = (request.get_json(silent=True) or {}).get("endpoint", "")
    db = get_db()
    db.execute("DELETE FROM push_subscriptions WHERE endpoint = ? AND user_id = ?", (endpoint, session["user_id"]))
    db.commit()
    return jsonify({"ok": True, "message": "Notifications are off for this device."})

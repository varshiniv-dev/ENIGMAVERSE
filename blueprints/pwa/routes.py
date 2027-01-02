import os

from flask import Blueprint, jsonify, redirect, render_template, request, session, url_for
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


# ---- protocol handler: web+enigma:vault, web+enigma:case/12 ----
_PROTOCOL_TARGETS = {"vault": "/vault", "puzzles": "/puzzle-tab", "cases": "/investigations",
                     "archive": "/hidden-archive", "code": "/programming", "omega": "/omega"}


@pwa_bp.route("/open")
def open_link():
    """Turns a web+enigma: link into a page. Only known destinations are allowed."""
    raw = (request.args.get("link") or "").strip()
    name = raw.split(":", 1)[1] if raw.lower().startswith("web+enigma:") else raw
    name = name.strip("/").lower()
    if name.startswith("case/") and name[5:].isdigit():
        return redirect(url_for("game.play_challenge", challenge_id=int(name[5:])))
    target = _PROTOCOL_TARGETS.get(name, "/dashboard")
    return redirect(target)


# ---- share target: text shared from another app into the Bureau ----
@pwa_bp.route("/share-target")
def share_target():
    """Shows text shared from another app. Nothing is saved automatically."""
    shared = {
        "title": (request.args.get("title") or "")[:200],
        "text": (request.args.get("text") or "")[:2000],
        "url": (request.args.get("url") or "")[:500],
    }
    return render_template("pwa/shared.html", shared=shared)


# ---- launch handler / file handler: a clue file (.enigma or .txt) is read in the browser ----
@pwa_bp.route("/clue-file")
def clue_file():
    """The page that opens a clue file. The file is read on the device and never uploaded."""
    return render_template("pwa/clue_file.html")


# ---- widget data: a public daily summary, no personal data ----
@pwa_bp.route("/api/widget/daily")
def widget_daily():
    from database import get_db
    row = get_db().execute(
        """SELECT title, description FROM challenges
           WHERE is_active = 1 AND room_id IS NULL AND payload_json NOT LIKE '%"series"%'
           ORDER BY challenge_id LIMIT 1"""
    ).fetchone()
    title = row["title"] if row else "The Bureau is open"
    detail = (row["description"] if row else "Open a case to begin.")[:180]
    return jsonify({"title": title, "detail": detail})

"""Player highlights on case documents. Only text that really appears in the document is accepted."""
import json
import re

from markupsafe import Markup, escape

MAX_PHRASE = 200


def _case(conn, challenge_id: int):
    row = conn.execute("SELECT payload_json FROM challenges WHERE challenge_id = ? AND is_active = 1",
                       (challenge_id,)).fetchone()
    if row is None:
        return None
    return {e["id"]: e["content"] for e in json.loads(row["payload_json"]).get("evidence", [])}


def get_highlights(conn, user_id: int, challenge_id: int) -> dict:
    out = {}
    for r in conn.execute(
        "SELECT evidence_id, phrase FROM doc_highlights WHERE user_id = ? AND challenge_id = ? ORDER BY created_at",
        (user_id, challenge_id),
    ).fetchall():
        out.setdefault(r["evidence_id"], []).append(r["phrase"])
    return out


def add_highlight(conn, user_id: int, challenge_id: int, evidence_id: str, phrase: str):
    docs = _case(conn, challenge_id)
    if docs is None:
        return False, {"error": "Case file not found."}
    if evidence_id not in docs:
        return False, {"error": "That document is not part of this case."}
    phrase = (phrase or "").strip()
    if not (2 <= len(phrase) <= MAX_PHRASE) or phrase not in docs[evidence_id]:
        return False, {"error": "Select a few words from the document to highlight."}
    conn.execute(
        "INSERT OR IGNORE INTO doc_highlights (user_id, challenge_id, evidence_id, phrase) VALUES (?, ?, ?, ?)",
        (user_id, challenge_id, evidence_id, phrase),
    )
    conn.commit()
    return True, {"highlights": get_highlights(conn, user_id, challenge_id)}


def remove_highlight(conn, user_id: int, challenge_id: int, evidence_id: str, phrase: str):
    conn.execute(
        "DELETE FROM doc_highlights WHERE user_id = ? AND challenge_id = ? AND evidence_id = ? AND phrase = ?",
        (user_id, challenge_id, evidence_id, phrase),
    )
    conn.commit()
    return True, {"highlights": get_highlights(conn, user_id, challenge_id)}


def highlight_html(text, phrases):
    """Escapes the document, then wraps each highlighted phrase in a mark. Safe against markup in the text."""
    text = "" if text is None else str(text)
    phrases = sorted({p for p in (phrases or []) if p}, key=len, reverse=True)
    if not phrases:
        return escape(text)
    pattern = re.compile("|".join(re.escape(p) for p in phrases))
    parts, pos = [], 0
    for m in pattern.finditer(text):
        parts.append(str(escape(text[pos:m.start()])))
        shown = escape(m.group(0))
        parts.append(f'<mark class="doc-mark" data-phrase="{escape(m.group(0))}" title="Click to remove">{shown}</mark>')
        pos = m.end()
    parts.append(str(escape(text[pos:])))
    return Markup("".join(parts))

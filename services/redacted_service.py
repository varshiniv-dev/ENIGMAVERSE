"""Redacted Files — interactive classified memo declassification mode.

Answers stay strictly on the server until verified. Completions are recorded in
`activity_logs` so no database schema migration is required.
"""
from typing import Any, Dict, List, Optional, Tuple
from services.auth_service import log_activity

_FILES: List[Dict[str, Any]] = [
    {
        "id": "memo-01",
        "code": "MEMO-01",
        "title": "Sub-Basement Transfer Order",
        "clearance": "LEVEL 2",
        "date": "2026-01-14",
        "text": (
            "At 03:14 UTC the night courier entered the sub-basement [REDACTED-1] "
            "using an expired brass badge. Rather than taking hardware, the visitor "
            "pulled Folder 000 from shelf seven and replaced it with a blank ledger. "
            "Camera 2 caught only the sound of a heavy [REDACTED-2] closing twice."
        ),
        "blanks": [
            {"key": "b1", "label": "REDACTED-1", "answer": "VAULT", "hint": "Secured room where classified folders and valuables are locked."},
            {"key": "b2", "label": "REDACTED-2", "answer": "DOOR", "hint": "Swings shut on hinges inside the hallway."},
        ],
    },
    {
        "id": "memo-02",
        "code": "MEMO-02",
        "title": "Shortwave Relay Incident",
        "clearance": "LEVEL 2",
        "date": "2026-02-02",
        "text": (
            "Monitoring station Delta logged a repeating three-pulse [REDACTED-1] "
            "broadcast across 14.230 MHz during total radio silence. When shifted back "
            "three letters, the header spelled a single warning word: [REDACTED-2]. "
            "No licensed operator claimed the transmission."
        ),
        "blanks": [
            {"key": "b1", "label": "REDACTED-1", "answer": "SIGNAL", "hint": "A radio transmission or coded pulse sent across airwaves."},
            {"key": "b2", "label": "REDACTED-2", "answer": "OBSIDIAN", "hint": "Dark volcanic glass — also the Relay Terminal passcode."},
        ],
    },
    {
        "id": "memo-03",
        "code": "MEMO-03",
        "title": "Snowcrest Biometric Anomaly",
        "clearance": "LEVEL 3",
        "date": "2026-02-19",
        "text": (
            "Before the mountain storm sealed the lodge road, a keycard registered to "
            "an agent marked deceased swiped in at 22:08. Fresh tracks in the [REDACTED-1] "
            "led from the rear shed to the radiator alcove, where investigators recovered "
            "a scorched [REDACTED-2] stamped with Project Omega insignia."
        ),
        "blanks": [
            {"key": "b1", "label": "REDACTED-1", "answer": "SNOW", "hint": "White winter ground covering the mountain lodge."},
            {"key": "b2", "label": "REDACTED-2", "answer": "BADGE", "hint": "ID card or metal credential worn by an agent."},
        ],
    },
    {
        "id": "memo-04",
        "code": "MEMO-04",
        "title": "Lighthouse Keeper Reassignment",
        "clearance": "LEVEL 3",
        "date": "2026-03-04",
        "text": (
            "Coastal watch noted the headland [REDACTED-1] flashing an unscheduled "
            "sequence through thick fog. Two identical logs arrived the next morning, "
            "yet only one keeper held a verified [REDACTED-2] matching the toll camera "
            "timestamp on the north road."
        ),
        "blanks": [
            {"key": "b1", "label": "REDACTED-1", "answer": "BEACON", "hint": "Guiding light emitted from the top of a lighthouse."},
            {"key": "b2", "label": "REDACTED-2", "answer": "ALIBI", "hint": "Proof that a suspect was somewhere else during the incident."},
        ],
    },
    {
        "id": "memo-05",
        "code": "MEMO-05",
        "title": "Protocol Omega Charter",
        "clearance": "EYES ONLY",
        "date": "2026-03-21",
        "text": (
            "Internal review confirms the missing dossier was never stolen. It was a "
            "deliberate seven-stage [REDACTED-1] designed to locate an operative capable "
            "of linking evidence, ciphers, scenes, and code without being told the final "
            "[REDACTED-2]. Welcome to the Bureau."
        ),
        "blanks": [
            {"key": "b1", "label": "REDACTED-1", "answer": "TEST", "hint": "An examination or trial built to evaluate someone's skill."},
            {"key": "b2", "label": "REDACTED-2", "answer": "ANSWER", "hint": "The solution revealed only after solving a puzzle."},
        ],
    },
]


def _log_action(file_code: str) -> str:
    return f"Declassified Redacted File: {file_code}"


def _render_unredacted(memo: Dict[str, Any]) -> str:
    text = memo["text"]
    for b in memo["blanks"]:
        text = text.replace(f"[{b['label']}]", b["answer"])
    return text


def get_redacted_overview(db, user_id: int) -> Dict[str, Any]:
    """Returns safe memo payloads (no answers for unsolved files)."""
    rows = db.execute(
        "SELECT action FROM activity_logs WHERE user_id = ? AND action LIKE 'Declassified Redacted File:%'",
        (user_id,),
    ).fetchall()
    solved_actions = {r["action"] for r in rows}

    items: List[Dict[str, Any]] = []
    solved_count = 0
    for memo in _FILES:
        done = _log_action(memo["code"]) in solved_actions
        if done:
            solved_count += 1
        items.append({
            "id": memo["id"],
            "code": memo["code"],
            "title": memo["title"],
            "clearance": memo["clearance"],
            "date": memo["date"],
            "solved": done,
            "display_text": _render_unredacted(memo) if done else memo["text"],
            "blanks": [
                {"key": b["key"], "label": b["label"], "hint": b["hint"]}
                for b in memo["blanks"]
            ],
        })

    return {
        "files": items,
        "solved": solved_count,
        "total": len(items),
        "percent": int(round((solved_count / len(items)) * 100)) if items else 0,
    }


def check_redacted_submission(db, user_id: int, file_id: str, guesses: Dict[str, str]) -> Tuple[bool, Dict[str, Any]]:
    memo: Optional[Dict[str, Any]] = next((m for m in _FILES if m["id"] == file_id), None)
    if not memo:
        return False, {"error": "Classified file not found."}

    correct_all = True
    results = {}
    for b in memo["blanks"]:
        guess = str((guesses or {}).get(b["key"], "")).strip().upper()
        matched = guess == b["answer"].upper()
        results[b["key"]] = matched
        if not matched:
            correct_all = False

    if correct_all:
        action = _log_action(memo["code"])
        exists = db.execute(
            "SELECT 1 FROM activity_logs WHERE user_id = ? AND action = ? LIMIT 1",
            (user_id, action),
        ).fetchone()
        if not exists:
            log_activity(db, user_id, action)
            db.commit()
        return True, {
            "ok": True,
            "correct": True,
            "results": results,
            "unredacted_text": _render_unredacted(memo),
            "message": f"{memo['code']} declassified. Full transcript restored.",
        }

    return True, {
        "ok": True,
        "correct": False,
        "results": results,
        "message": "One or more redacted terms do not match the archive record. Check the hints and try again.",
    }

"""THE OMEGA PROJECT — 7-chapter interconnected narrative hub.

Computes chapter completion directly from existing database records (cases,
puzzle dimension, walkthrough scene, Code Lab, and Secret Vaults), so no new
database migrations are needed and SQLite/PostgreSQL stay identical.
"""
from typing import Any, Dict, List, Optional
from services.scene_service import SCENE_ID as SNOWFALL_SCENE_ID

OMEGA_CHAPTERS: List[Dict[str, Any]] = [
    {
        "no": 1,
        "code": "OMEGA-01",
        "title": "The Missing File",
        "subtitle": "Where the erasure began",
        "handler": "Detective Nyx",
        "requirement_label": "Solve Case #01: The Missing Prototype",
        "check_kind": "challenge_title",
        "check_target": "Case #01: The Missing Prototype",
        "target_endpoint": "game.investigations",
        "target_label": "Open Case Archive",
        "fragment": "SILENCE",
        "briefing": (
            "At 03:14 UTC an internal courier signed out Folder 000-Ω from the sub-basement vault. "
            "No alarm tripped. The only anomaly left behind was a prototype theft report scrubbed "
            "halfway through archiving — Case #01. Someone wanted the trail buried under routine paperwork."
        ),
        "intercept": (
            "[ARCHIVE LOG // 03:14:09]\n"
            "USER: <REDACTED>\n"
            "ACTION: EXPUNGE_RECORD -> REF #001\n"
            "NOTE: \"If the prototype vanishes, nobody looks at the ledger behind it.\""
        ),
        "debrief": (
            "Recovered slip inside the prototype dossier: a handwritten stamp reading 'SILENCE' "
            "and a frequency offset matching the Bureau's decommissioned shortwave relay."
        ),
    },
    {
        "no": 2,
        "code": "OMEGA-02",
        "title": "The Anonymous Transmission",
        "subtitle": "A ghost on the old frequency",
        "handler": "Professor Cipher",
        "requirement_label": "Solve any Cipher Chain or Puzzle Dimension trial",
        "check_kind": "puzzle_count",
        "check_target": 1,
        "target_endpoint": "play.series_index",
        "target_label": "Open Puzzle Series",
        "fragment": "BEGINS",
        "briefing": (
            "Minutes after Case #01 went dark, the relay picked up a looping shifted broadcast. "
            "No callsign, no sender metadata — only clean ciphertext meant for someone trained to "
            "read beneath the noise. Prove your cryptanalysis clearance to trace the header."
        ),
        "intercept": (
            "[SIGNAL INTERCEPT // 14.230 MHz]\n"
            "CARRIER: UNREGISTERED\n"
            "PAYLOAD: ...---... // SHIFT DETECTED // REPEAT x3\n"
            "DECODED FRAGMENT: \"THE LODGE STILL HOLDS THE THIRD KEY.\""
        ),
        "debrief": (
            "Embedded in the parity bits of the transmission: coordinates for Snowcrest Lodge "
            "and the single keyword 'BEGINS'."
        ),
    },
    {
        "no": 3,
        "code": "OMEGA-03",
        "title": "The Forgotten Agent",
        "subtitle": "Footprints in fresh snow",
        "handler": "Agent Raven",
        "requirement_label": "Solve the Snowcrest Lodge walkthrough scene",
        "check_kind": "scene_solved",
        "check_target": SNOWFALL_SCENE_ID,
        "target_endpoint": "scene.walkthrough",
        "target_label": "Enter Snowfall Scene",
        "fragment": "BEHIND",
        "briefing": (
            "An operative erased from the roster years ago surfaced at Snowcrest Lodge just before "
            "the storm sealed the mountain pass. Walk the scene, gather physical evidence, question "
            "everyone inside, and expose the truth before the trail freezes over."
        ),
        "intercept": (
            "[FIELD DISPATCH // SNOWCREST]\n"
            "VISIBILITY: < 15m\n"
            "STATUS: AGENT FILE MARKED 'DECEASED' IN 2019 — BIOMETRICS SAY OTHERWISE.\n"
            "DIRECTIVE: CONFIRM WHO ACTUALLY LEFT THE KEYCARD."
        ),
        "debrief": (
            "Behind the lodge radiator sat a burned badge holder stamped with Project Omega "
            "clearance and one word scratched into the brass: 'BEHIND'."
        ),
    },
    {
        "no": 4,
        "code": "OMEGA-04",
        "title": "The Red Room",
        "subtitle": "Closed doors, high bids",
        "handler": "Agent Raven",
        "requirement_label": "Solve Case #02: The Midnight Auction Heist",
        "check_kind": "challenge_title",
        "check_target": "Case #02: The Midnight Auction Heist",
        "target_endpoint": "game.investigations",
        "target_label": "Open Case Archive",
        "fragment": "EVERY",
        "briefing": (
            "The lodge ledger points to a private auction ring nicknamed the Red Room — where "
            "stolen dossiers change hands beneath legitimate antique sales. Reconstruct the "
            "break-in timeline from Case #02 and find who killed the breakers."
        ),
        "intercept": (
            "[SURVEILLANCE AUDIO // GALLERY B]\n"
            "00:41:12 — [LIGHTS DROP]\n"
            "00:41:19 — \"Forget the painting. Take the brass folio marked IV.\"\n"
            "00:41:28 — [SIGNAL LOST]"
        ),
        "debrief": (
            "Inside the auction catalog margin, invisible under standard lighting, a bidder's mark "
            "spells out 'EVERY' beside a coastal lighthouse sketch."
        ),
    },
    {
        "no": 5,
        "code": "OMEGA-05",
        "title": "The False Identity",
        "subtitle": "Two stories, one beacon",
        "handler": "Detective Nyx",
        "requirement_label": "Solve Case #04: The Lighthouse Signal",
        "check_kind": "challenge_title",
        "check_target": "Case #04: The Lighthouse Signal",
        "target_endpoint": "game.investigations",
        "target_label": "Open Case Archive",
        "fragment": "LOCKED",
        "briefing": (
            "A light on the headland flashed an unauthorized sequence during last week's fog bank. "
            "The station logs don't match the toll cameras, and someone on the roster isn't who "
            "their passport claims. Cross-check the alibis in Case #04."
        ),
        "intercept": (
            "[COAST WATCH // HEADLAND RELAY]\n"
            "BEACON: OVERRIDE ENGAGED (MANUAL)\n"
            "CREDENTIAL: RETIRED KEEPER — ISSUED 11 YEARS AGO\n"
            "ANOMALY: TWO IDENTITIES CHECKED IN AT THE SAME MINUTE."
        ),
        "debrief": (
            "The duplicate badge carried a ciphered return address and the fourth verification "
            "word: 'LOCKED'."
        ),
    },
    {
        "no": 6,
        "code": "OMEGA-06",
        "title": "The Last Experiment",
        "subtitle": "Proof in clean logic",
        "handler": "Byte",
        "requirement_label": "Complete at least 1 Python trial in Code Lab",
        "check_kind": "prog_count",
        "check_target": 1,
        "target_endpoint": "game.programming_list",
        "target_label": "Enter Code Lab",
        "fragment": "DOOR",
        "briefing": (
            "Omega's architects left behind a forensic script sandbox designed to lock out anyone "
            "who relies on guesswork. Prove your algorithmic clearance by passing a live trial in "
            "the Code Lab to reconstruct the final checksum."
        ),
        "intercept": (
            "[CODE LAB // SANDBOX TELEMETRY]\n"
            "KERNEL: ISOLATED PYTHON 3\n"
            "CHECKSUM STATUS: AWAITING DETERMINISTIC VERIFICATION\n"
            "NOTE: \"Machines don't lie. Bad logic does.\""
        ),
        "debrief": (
            "The sandbox returned a green trace and decoded the final index label from the "
            "commented header: 'DOOR'."
        ),
    },
    {
        "no": 7,
        "code": "OMEGA-07",
        "title": "The Omega Protocol",
        "subtitle": "Unseal what was never meant to open",
        "handler": "The Archivist",
        "requirement_label": "Unseal at least 1 Secret Vault",
        "check_kind": "vault_count",
        "check_target": 1,
        "target_endpoint": "game.vault",
        "target_label": "Enter Secret Vaults",
        "fragment": "HERE",
        "briefing": (
            "Every lead converges inside the Bureau's multi-stage escape vaults. Decode every "
            "chamber digit, enter the master lock sequence, and unseal the final Omega dossier "
            "before the protocol resets."
        ),
        "intercept": (
            "[PROTOCOL OMEGA // FINAL SEAL]\n"
            "VAULT STATUS: ARMED\n"
            "CLEARANCE REQUIRED: MASTER COMBINATION VERIFIED\n"
            "MESSAGE: \"Only operatives who connect every thread deserve the archive.\""
        ),
        "debrief": (
            "Omega Protocol complete. The sealed archive confirms the truth: the missing file was "
            "never stolen — it was a field test built to recruit the Bureau's next Director."
        ),
    },
]


def _find_challenge_id(db, title: str) -> Optional[int]:
    row = db.execute(
        "SELECT challenge_id FROM challenges WHERE title = ? AND is_active = 1 LIMIT 1",
        (title,),
    ).fetchone()
    return row["challenge_id"] if row else None


def _is_chapter_complete(db, user_id: int, ch: Dict[str, Any]) -> bool:
    kind = ch["check_kind"]
    target = ch["check_target"]

    if kind == "challenge_title":
        row = db.execute(
            """
            SELECT 1 FROM progress p
            JOIN challenges c ON c.challenge_id = p.challenge_id
            WHERE p.user_id = ? AND p.status = 'completed' AND c.title = ?
            LIMIT 1
            """,
            (user_id, target),
        ).fetchone()
        return row is not None

    if kind == "puzzle_count":
        row = db.execute(
            """
            SELECT COUNT(*) AS c FROM progress p
            JOIN challenges c ON c.challenge_id = p.challenge_id
            JOIN categories cat ON cat.category_id = c.category_id
            WHERE p.user_id = ? AND p.status = 'completed'
              AND cat.category_name = 'Puzzle Dimension'
            """,
            (user_id,),
        ).fetchone()
        return (row["c"] if row else 0) >= int(target)

    if kind == "scene_solved":
        row = db.execute(
            """
            SELECT 1 FROM scene_events
            WHERE user_id = ? AND scene_id = ? AND kind = 'solved' AND ref = 'done'
            LIMIT 1
            """,
            (user_id, target),
        ).fetchone()
        return row is not None

    if kind == "prog_count":
        row = db.execute(
            "SELECT COUNT(*) AS c FROM programming_progress WHERE user_id = ? AND status = 'completed'",
            (user_id,),
        ).fetchone()
        return (row["c"] if row else 0) >= int(target)

    if kind == "vault_count":
        row = db.execute(
            "SELECT COUNT(*) AS c FROM room_completions WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        return (row["c"] if row else 0) >= int(target)

    return False


def get_omega_overview(db, user_id: int) -> Dict[str, Any]:
    """Builds live Omega Project progress, locking/unlocking chapters in order."""
    chapters: List[Dict[str, Any]] = []
    prev_done = True  # Chapter 1 is always unlocked.
    completed_count = 0

    for ch in OMEGA_CHAPTERS:
        done = _is_chapter_complete(db, user_id, ch)
        unlocked = prev_done or done
        if done:
            completed_count += 1
        prev_done = done

        challenge_id = (
            _find_challenge_id(db, ch["check_target"])
            if ch["check_kind"] == "challenge_title"
            else None
        )

        # Never expose fragment or debrief until the chapter is actually completed.
        chapters.append({
            "no": ch["no"],
            "code": ch["code"],
            "title": ch["title"],
            "subtitle": ch["subtitle"],
            "handler": ch["handler"],
            "requirement_label": ch["requirement_label"],
            "target_endpoint": "game.play_challenge" if challenge_id else ch["target_endpoint"],
            "target_challenge_id": challenge_id,
            "target_label": "Open Case File" if challenge_id else ch["target_label"],
            "unlocked": unlocked,
            "completed": done,
            "status": "completed" if done else ("active" if unlocked else "locked"),
            "fragment": ch["fragment"] if done else None,
            "briefing": ch["briefing"] if unlocked else None,
            "intercept": ch["intercept"] if unlocked else None,
            "debrief": ch["debrief"] if done else None,
        })

    total = len(chapters)
    percent = int(round((completed_count / total) * 100)) if total else 0
    assembled_phrase = " ".join(
        c["fragment"] if c["completed"] else "████" for c in chapters
    )

    return {
        "chapters": chapters,
        "completed": completed_count,
        "total": total,
        "percent": percent,
        "all_complete": completed_count == total,
        "assembled_phrase": assembled_phrase,
    }


def get_omega_chapter(db, user_id: int, chapter_no: int) -> Optional[Dict[str, Any]]:
    overview = get_omega_overview(db, user_id)
    for idx, ch in enumerate(overview["chapters"]):
        if ch["no"] == chapter_no:
            return {
                "chapter": ch,
                "prev_no": overview["chapters"][idx - 1]["no"] if idx > 0 else None,
                "next_no": overview["chapters"][idx + 1]["no"] if idx + 1 < len(overview["chapters"]) else None,
                "overview": overview,
            }
    return None

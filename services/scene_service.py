"""The Himalayan Snowfall Case: a walk-through crime scene with inspectable
hotspots, authored interviews, and a server-checked deduction.

All answers, clue requirements and reveals live on the server. The browser only
ever sends IDs, which are validated here."""
import sqlite3

from services.scene_generator import MAX_SEED, build_scene

SCENE_ID = "himalayan"
GENERATED_PREFIX = "gen"
DEDUCTION_MIN_CLUES = 3

SCENE = {
    "title": "The Himalayan Snowfall Case",
    "briefing": (
        "Snow has sealed the mountain road above Snowcrest Lodge. At dawn, the courier "
        "Pema Dolkar was found in the boiler room, cold and unconscious. The lodge heating "
        "had been off all night. Walk the scene, inspect what looks wrong, and question "
        "the three people who were in the building."
    ),
    "canvas": {"width": 880, "height": 480},
    "start": {"x": 430, "y": 380},
    "hotspots": [
        {"id": "boiler", "label": "Boiler room valve", "x": 90, "y": 120, "w": 110, "h": 90,
         "clue": "c_valve", "text": "The boiler valve is shut. Someone closed it from the inside, and the handle still carries a glove print."},
        {"id": "logbook", "label": "Front desk logbook", "x": 360, "y": 70, "w": 120, "h": 70,
         "clue": "c_logbook", "text": "At 21:10, the key to the store room was signed out by 'K. Wangdi'. The line below it is torn out."},
        {"id": "footprints", "label": "Footprints in the snow", "x": 640, "y": 330, "w": 130, "h": 90,
         "clue": "c_footprints", "text": "Two sets of boot prints lead to the boiler door. Only one set leaves. The other stops at the lodge wall."},
        {"id": "teacup", "label": "Teacup by the stove", "x": 300, "y": 300, "w": 80, "h": 60,
         "clue": "c_teacup", "text": "A teacup with a faint lipstick mark. The room upstairs was reported empty all night."},
        {"id": "radio", "label": "Radio tower panel", "x": 740, "y": 90, "w": 90, "h": 90,
         "clue": None, "text": "The lodge radio log shows nothing unusual. The antenna is clean and the batteries are full."},
    ],
    "clues": {
        "c_valve": "The boiler was shut off from inside the boiler room.",
        "c_logbook": "The store room key was signed out by K. Wangdi at 21:10.",
        "c_footprints": "Only one person walked away from the boiler door.",
        "c_teacup": "A second guest was in the lodge but was not in her room.",
        "c_keys": "Karma admits the store room key was his, and that he gave it to no one.",
        "c_alibi_break": "Sonam's story about the stables does not match the stable log.",
    },
    "characters": {
        "karma": {
            "name": "Karma Wangdi", "role": "Lodge manager", "x": 150, "y": 220,
            "options": [
                {"id": "alibi", "label": "Where were you at 21:10?",
                 "reply": "Doing the rounds. I was in the lobby the whole time.",
                 "requires": None, "reveals": None},
                {"id": "key", "label": "Who signed out the store room key?",
                 "reply": "It was me. Nobody else has access to it.",
                 "requires": "c_logbook", "reveals": "c_keys"},
            ],
        },
        "sonam": {
            "name": "Sonam Lhamo", "role": "Mountain guide", "x": 520, "y": 230,
            "options": [
                {"id": "stables", "label": "Where were you last night?",
                 "reply": "In the stables with the horses. I came in at midnight.",
                 "requires": None, "reveals": None},
                {"id": "stable_log", "label": "The stable log says otherwise. Explain.",
                 "reply": "Fine, I left the stables for twenty minutes. That is all.",
                 "requires": "c_keys", "reveals": "c_alibi_break"},
            ],
        },
        "elena": {
            "name": "Elena Voss", "role": "Travel writer", "x": 740, "y": 230,
            "options": [
                {"id": "room", "label": "Did you leave your room?",
                 "reply": "No. I slept. I was not out of bed once.",
                 "requires": None, "reveals": None},
                {"id": "tea", "label": "Whose teacup is by the stove?",
                 "reply": "Mine, I suppose. I went down for tea. I didn't want anyone to know.",
                 "requires": "c_teacup", "reveals": None},
            ],
        },
    },
    "suspects": {"karma": "Karma Wangdi", "sonam": "Sonam Lhamo", "elena": "Elena Voss"},
    "hints": [
        "The boiler room was locked from the inside. Who could reach it?",
        "Look at the logbook first. Someone signed out a key that night.",
        "The culprit's name is on the store room key and on the boiler's glove print.",
    ],
    "answer": "karma",
}


def resolve_scene(scene_id: str) -> dict | None:
    """Return the scene for an ID: the hand-built Snowfall case or a generated seed."""
    if scene_id == SCENE_ID:
        return SCENE
    if isinstance(scene_id, str) and scene_id.startswith(GENERATED_PREFIX):
        digits = scene_id[len(GENERATED_PREFIX):]
        if digits.isdigit() and 1 <= int(digits) <= MAX_SEED:
            return build_scene(int(digits))
    return None


def _events(conn, user_id: int, scene_id: str, kind: str) -> set:
    rows = conn.execute(
        "SELECT ref FROM scene_events WHERE user_id = ? AND scene_id = ? AND kind = ?",
        (user_id, scene_id, kind),
    ).fetchall()
    return {r["ref"] for r in rows}


def _record(conn, user_id: int, scene_id: str, kind: str, ref: str) -> None:
    conn.execute(
        "INSERT OR IGNORE INTO scene_events (user_id, scene_id, kind, ref) VALUES (?, ?, ?, ?)",
        (user_id, scene_id, kind, ref),
    )


def _reveal(conn, user_id: int, scene: dict, scene_id: str, clue_id: str | None) -> dict | None:
    if not clue_id:
        return None
    _record(conn, user_id, scene_id, "clue", clue_id)
    return {"id": clue_id, "text": scene["clues"][clue_id]}


def get_state(conn: sqlite3.Connection, user_id: int, scene_id: str = SCENE_ID) -> dict:
    scene = resolve_scene(scene_id) or SCENE
    inspected = _events(conn, user_id, scene_id, "inspect")
    clues = _events(conn, user_id, scene_id, "clue")
    talked = _events(conn, user_id, scene_id, "talk")  # "character:option"
    solved = "done" in _events(conn, user_id, scene_id, "solved")

    characters = {}
    for cid, char in scene["characters"].items():
        options = []
        for opt in char["options"]:
            unlocked = opt["requires"] is None or opt["requires"] in clues
            options.append({
                "id": opt["id"],
                "label": opt["label"] if unlocked else "Locked: find more evidence first",
                "locked": not unlocked,
                "asked": f"{cid}:{opt['id']}" in talked,
                "reply": opt["reply"] if f"{cid}:{opt['id']}" in talked else None,
            })
        characters[cid] = {"name": char["name"], "role": char["role"],
                           "x": char["x"], "y": char["y"], "options": options}

    return {
        "scene_id": scene_id,
        "title": scene["title"],
        "briefing": scene["briefing"],
        "canvas": scene["canvas"],
        "start": scene["start"],
        "palette": scene.get("palette"),
        "hotspots": [
            {k: h[k] for k in ("id", "label", "x", "y", "w", "h")} | {"inspected": h["id"] in inspected}
            for h in scene["hotspots"]
        ],
        "characters": characters,
        "clues": [{"id": c, "text": scene["clues"][c]} for c in sorted(clues) if c in scene["clues"]],
        "clue_count": len(clues),
        "min_clues_for_deduction": DEDUCTION_MIN_CLUES,
        "suspects": scene["suspects"],
        "solved": solved,
        "hints_total": len(scene.get("hints", [])),
        "hints_revealed": [scene["hints"][i] for i in range(len(scene.get("hints", [])))
                           if str(i + 1) in _events(conn, user_id, scene_id, "hint")],
        "inspected_count": len(inspected),
        "total_hotspots": len(scene["hotspots"]),
        "talked_count": len(talked),
    }


def inspect(conn, user_id: int, hotspot_id: str, scene_id: str = SCENE_ID):
    scene = resolve_scene(scene_id)
    if scene is None:
        return False, {"error": "Unknown scene."}
    hotspot = next((h for h in scene["hotspots"] if h["id"] == hotspot_id), None)
    if hotspot is None:
        return False, {"error": "Unknown object."}
    _record(conn, user_id, scene_id, "inspect", hotspot_id)
    clue = _reveal(conn, user_id, scene, scene_id, hotspot["clue"])
    conn.commit()
    return True, {"text": hotspot["text"], "clue": clue}


def talk(conn, user_id: int, character_id: str, option_id: str, scene_id: str = SCENE_ID):
    scene = resolve_scene(scene_id)
    if scene is None:
        return False, {"error": "Unknown scene."}
    char = scene["characters"].get(character_id)
    if char is None:
        return False, {"error": "Unknown character."}
    opt = next((o for o in char["options"] if o["id"] == option_id), None)
    if opt is None:
        return False, {"error": "Unknown question."}
    clues = _events(conn, user_id, scene_id, "clue")
    if opt["requires"] and opt["requires"] not in clues:
        return False, {"error": "You need more evidence before asking that."}
    _record(conn, user_id, scene_id, "talk", f"{character_id}:{option_id}")
    clue = _reveal(conn, user_id, scene, scene_id, opt["reveals"])
    conn.commit()
    return True, {"reply": opt["reply"], "clue": clue}


def deduce(conn, user_id: int, suspect_id: str, scene_id: str = SCENE_ID):
    scene = resolve_scene(scene_id)
    if scene is None:
        return False, {"error": "Unknown scene."}
    if suspect_id not in scene["suspects"]:
        return False, {"error": "Unknown suspect."}
    clues = _events(conn, user_id, scene_id, "clue")
    if len(clues) < DEDUCTION_MIN_CLUES:
        return False, {"error": f"Gather at least {DEDUCTION_MIN_CLUES} pieces of evidence before accusing anyone."}
    if suspect_id == scene["answer"]:
        _record(conn, user_id, scene_id, "solved", "done")
        conn.commit()
        return True, {"correct": True, "message": f"Case closed. {scene['suspects'][suspect_id]} is responsible."}
    return True, {"correct": False, "message": "The evidence does not support that accusation. Look again."}


def get_unresolved_leads(conn, user_id: int, limit: int = 5) -> list[dict]:
    """Open threads drawn from real progress: scene work and unsolved case files."""
    leads = []
    state = get_state(conn, user_id)
    if not state["solved"]:
        if state["inspected_count"] < state["total_hotspots"]:
            left = state["total_hotspots"] - state["inspected_count"]
            leads.append({"title": "Snowcrest Lodge scene", "detail": f"{left} object(s) not yet inspected.",
                          "url_endpoint": "scene.walkthrough"})
        untalked = sum(1 for c in state["characters"].values() if not any(o["asked"] for o in c["options"]))
        if untalked > 0:
            leads.append({"title": "Interviews", "detail": f"{untalked} suspect(s) you have not questioned yet.",
                          "url_endpoint": "scene.walkthrough"})
        if state["clue_count"] >= DEDUCTION_MIN_CLUES:
            leads.append({"title": "Your deduction", "detail": "You have enough evidence to make an accusation.",
                          "url_endpoint": "scene.walkthrough"})

    cases = conn.execute(
        """
        SELECT ch.challenge_id, ch.title, COALESCE(p.status, 'not_started') AS status
        FROM challenges ch
        JOIN categories cat ON cat.category_id = ch.category_id
        LEFT JOIN progress p ON p.challenge_id = ch.challenge_id AND p.user_id = ?
        WHERE cat.category_name = 'Investigation Mode' AND ch.is_active = 1
          AND COALESCE(p.status, '') != 'completed'
        ORDER BY ch.challenge_id ASC
        """,
        (user_id,),
    ).fetchall()
    for c in cases:
        leads.append({"title": c["title"],
                      "detail": "Case file still open." if c["status"] == "in_progress" else "Case file not started.",
                      "url_endpoint": "game.play_challenge", "challenge_id": c["challenge_id"]})
    return leads[:limit]


def reveal_next_hint(conn, user_id: int, scene_id: str = SCENE_ID):
    scene = resolve_scene(scene_id)
    if scene is None:
        return False, {"error": "Unknown scene."}
    hints = scene.get("hints", [])
    revealed = _events(conn, user_id, scene_id, "hint")
    for i, text in enumerate(hints, start=1):
        if str(i) not in revealed:
            _record(conn, user_id, scene_id, "hint", str(i))
            conn.commit()
            return True, {"hint": text, "number": i, "total": len(hints)}
    return False, {"error": "You have used every hint for this case."}

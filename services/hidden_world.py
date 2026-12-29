"""The Hidden Archive: a second world that opens as the player's real progress grows.
Each area is unlocked from saved records (vault completions and solved cases), never from the browser."""

AREAS = [
    {"key": "archive", "name": "East Conservatory Archive", "image": "scenes/east-conservatory-archive.jpg",
     "story": "Behind the Lost Pirate Vault's last door, the estate's archive opens. Something here has been waiting for someone to read it.",
     "needs": "vault:The Lost Pirate Vault", "action": "case:Case #08"},
    {"key": "lab", "name": "Forensic Examination Lab", "image": "scenes/forensic-examination-lab.jpg",
     "story": "The ledger's codes lead to a laboratory where every sample has a label and every label has a lie.",
     "needs": "vault:The Captain\'s Ledger", "action": "vault:The Captain\'s Ledger"},
    {"key": "corridor", "name": "Sealed Record Corridor", "image": "scenes/sealed-record-corridor.jpg",
     "story": "A corridor of locked records. The Omega Project keeps its files here.",
     "needs": "case:Case #08", "action": "omega"},
]


def _vault_done(conn, user_id, title):
    return conn.execute(
        """SELECT 1 FROM room_completions rc JOIN rooms r ON r.room_id = rc.room_id
           WHERE rc.user_id = ? AND r.title = ?""", (user_id, title)).fetchone() is not None


def _case_done(conn, user_id, title_part):
    return conn.execute(
        """SELECT 1 FROM progress p JOIN challenges ch ON ch.challenge_id = p.challenge_id
           WHERE p.user_id = ? AND p.status = 'completed' AND ch.title LIKE ?""",
        (user_id, title_part + "%")).fetchone() is not None


def world_status(conn, user_id):
    unlocked_flags = {}
    result = []
    for area in AREAS:
        kind, _, target = area["needs"].partition(":")
        if kind == "vault":
            ok = _vault_done(conn, user_id, target.replace("\\", ""))
        else:
            ok = _case_done(conn, user_id, target.replace("\\", ""))
        unlocked_flags[area["key"]] = ok
        result.append({**area, "unlocked": ok})
    return result

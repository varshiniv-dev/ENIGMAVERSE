"""Safe, simulated Bureau Relay Terminal (Hidden Archive + Easter Egg).

Pure in-memory dispatch table — no shell, no eval, no filesystem access.
Logs discovered secrets into the existing `activity_logs` table.
"""
from typing import Dict, Tuple
from services.auth_service import log_activity
from services.omega_service import get_omega_overview
from services.scoring_service import get_level_progress

# Decryption code: players can deduce it from `cat dead_drop.log` + `cat cipher_note.txt`.
# Caesar shift +3 applied to "OBSIDIAN" -> "REVLGLDQ".
_SECRET_CODE = "OBSIDIAN"

_ARCHIVE_FILES: Dict[str, str] = {
    "readme.txt": (
        "BUREAU RELAY TERMINAL // INTERNAL NOTICE\n"
        "-----------------------------------------\n"
        "If you found this console, your clearance is higher than average.\n"
        "Inspect the directory with `ls` and read files with `cat <name>`.\n"
        "One encrypted drop remains sealed: `omega_override.enc`.\n"
        "Decrypt it with `decrypt <PASSCODE>` once you piece together the clue."
    ),
    "dead_drop.log": (
        "[DEAD DROP // NODE 09]\n"
        "TIMESTAMP: 03:19:44 UTC\n"
        "COURIER: UNKNOWN\n"
        "NOTE: \"Keystone word is shifted forward by THREE letters.\n"
        "       Recover it from `cipher_note.txt` and pass it to `decrypt`.\""
    ),
    "cipher_note.txt": (
        "[INTERCEPTED SLIP // REDACTED]\n"
        "CIPHERTEXT: REVLGLDQ\n"
        "HINT: Caesar shift (-3 to decode). Single uppercase word."
    ),
    "omega_override.enc": (
        "[ACCESS DENIED — ENCRYPTED PAYLOAD]\n"
        "Use `decrypt <PASSCODE>` to unlock this dossier."
    ),
}

_DECRYPTED_DROP = (
    "[ACCESS GRANTED // HIDDEN ARCHIVE UNSEALED]\n"
    "==========================================\n"
    "CLASSIFICATION: EYES ONLY — PROJECT OMEGA\n"
    "CODENAME: OBSIDIAN\n\n"
    "You cracked the relay drop. Most operatives never look beneath the surface.\n"
    "Remember: the seven chapters at /omega are connected — Case #01 opens the\n"
    "chain, and the Secret Vaults hold the final key.\n\n"
    "EVENT LOGGED: Hidden Archive discovered."
)


def execute_terminal_command(db, user: dict, raw_command: str) -> Tuple[str, str]:
    """Executes one safe simulated terminal command. Returns (output, tone)."""
    cmd_line = (raw_command or "").strip()[:120]
    if not cmd_line:
        return "", "normal"

    parts = cmd_line.split(None, 1)
    cmd = parts[0].lower()
    arg = parts[1].strip() if len(parts) > 1 else ""
    uid = user["user_id"]

    if cmd == "help":
        return (
            "AVAILABLE COMMANDS\n"
            "  help              Show this reference\n"
            "  whoami            Display operative dossier & clearance\n"
            "  status            Live Bureau & Omega Project telemetry\n"
            "  ls                List files in the hidden relay archive\n"
            "  cat <filename>    Read an archive file\n"
            "  decrypt <code>    Attempt to unlock omega_override.enc\n"
            "  omega             Show status link to The Omega Project\n"
            "  clear             Clear terminal output"
        ), "normal"

    if cmd == "whoami":
        lvl = get_level_progress(user["total_xp"])
        return (
            f"OPERATIVE: {user['username']}\n"
            f"ROLE:      {user['role'].upper()}\n"
            f"RANK:      LVL {lvl['level']} — {lvl['rank']}\n"
            f"TOTAL XP:  {user['total_xp']}"
        ), "accent"

    if cmd == "status":
        omega = get_omega_overview(db, uid)
        return (
            "BUREAU RELAY TELEMETRY\n"
            "  SERVER VALIDATION: ONLINE\n"
            f"  OMEGA CHAPTERS:    {omega['completed']} / {omega['total']} ({omega['percent']}%)\n"
            f"  CIPHER PHRASE:     {omega['assembled_phrase']}\n"
            "  HIDDEN DROP:       LOCKED (see `ls`)"
        ), "accent"

    if cmd == "ls":
        return (
            "README.txt          dead_drop.log\n"
            "cipher_note.txt     omega_override.enc [LOCKED]"
        ), "normal"

    if cmd == "cat":
        if not arg:
            return "Usage: cat <filename>  (try `ls` first)", "warn"
        key = arg.lower()
        if key not in _ARCHIVE_FILES:
            return f"cat: {arg}: No such file in relay archive.", "error"
        return _ARCHIVE_FILES[key], "normal"

    if cmd == "decrypt":
        if not arg:
            return "Usage: decrypt <PASSCODE>", "warn"
        if arg.upper() == _SECRET_CODE:
            already = db.execute(
                "SELECT 1 FROM activity_logs WHERE user_id = ? AND action = ? LIMIT 1",
                (uid, "Unlocked Hidden Archive via Relay Terminal"),
            ).fetchone()
            if not already:
                log_activity(db, uid, "Unlocked Hidden Archive via Relay Terminal")
                db.commit()
            return _DECRYPTED_DROP, "success"
        return (
            f"DECRYPTION FAILED for '{arg.upper()}'.\n"
            "Check `dead_drop.log` and `cipher_note.txt` for the shift clue."
        ), "error"

    if cmd == "omega":
        return "Directive dossier located at: /omega", "accent"

    if cmd in ("sudo", "rm", "chmod", "chown", "curl", "wget"):
        return f"SECURITY ALERT: '{cmd}' is disabled on this hardened Bureau relay.", "error"

    return f"Unknown command: '{cmd}'. Type `help` for available commands.", "warn"

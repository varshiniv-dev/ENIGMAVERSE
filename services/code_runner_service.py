import ast
import json
import sqlite3
import subprocess
import sys
from typing import Any, Dict, List, Tuple
from services.auth_service import log_activity
from services.scoring_service import calculate_level

FORBIDDEN_CALLS = {
    "open", "eval", "exec", "compile", "__import__", "input",
    "getattr", "setattr", "delattr", "globals", "locals", "vars", "dir",
}


def validate_python_ast(source_code: str) -> Tuple[bool, str]:
    """Static AST security check rejecting imports, dunder access, and unsafe builtins."""
    if not source_code or len(source_code) > 15000:
        return False, "Code must be between 1 and 15,000 characters."

    try:
        tree = ast.parse(source_code)
    except SyntaxError as exc:
        return False, f"SyntaxError on line {exc.lineno}: {exc.msg}"

    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            return False, "Security Policy: 'import' statements are disabled in the Code Lab sandbox."
        if isinstance(node, ast.Attribute) and node.attr.startswith("__"):
            return False, f"Security Policy: Access to dunder attribute '{node.attr}' is prohibited."
        if isinstance(node, ast.Name) and node.id.startswith("__"):
            return False, f"Security Policy: Identifier '{node.id}' is prohibited."
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in FORBIDDEN_CALLS:
                return False, f"Security Policy: Builtin '{node.func.id}()' is restricted in the sandbox."

    return True, "AST check passed"


_WORKER_HARNESS = r"""
import io
import json
import sys
from contextlib import redirect_stdout

SAFE_BUILTINS = {
    "abs": abs, "all": all, "any": any, "bin": bin, "bool": bool,
    "chr": chr, "dict": dict, "divmod": divmod, "enumerate": enumerate,
    "filter": filter, "float": float, "format": format, "frozenset": frozenset,
    "hex": hex, "int": int, "isinstance": isinstance, "len": len,
    "list": list, "map": map, "max": max, "min": min, "oct": oct,
    "ord": ord, "pow": pow, "print": print, "range": range,
    "reversed": reversed, "round": round, "set": set, "slice": slice,
    "sorted": sorted, "str": str, "sum": sum, "tuple": tuple, "zip": zip,
    "ValueError": ValueError, "TypeError": TypeError, "KeyError": KeyError,
    "IndexError": IndexError, "Exception": Exception,
}

payload = json.loads(sys.stdin.read())
code = payload["code"]
func_name = payload["function_name"]
test_cases = payload["test_cases"]

sandbox_globals = {"__builtins__": SAFE_BUILTINS}
stdout_buf = io.StringIO()

try:
    with redirect_stdout(stdout_buf):
        exec(compile(code, "<investigator_lab>", "exec"), sandbox_globals, sandbox_globals)
except Exception as e:
    print(json.dumps({"ok": False, "error": f"{type(e).__name__}: {e}", "stdout": stdout_buf.getvalue()[:1000]}))
    sys.exit(0)

target_fn = sandbox_globals.get(func_name)
if not callable(target_fn):
    print(json.dumps({"ok": False, "error": f"Function '{func_name}' was not defined.", "stdout": stdout_buf.getvalue()[:1000]}))
    sys.exit(0)

results = []
all_passed = True
for idx, tc in enumerate(test_cases, start=1):
    args = tc.get("args", [])
    expected = tc.get("expected")
    hidden = bool(tc.get("hidden", False))
    try:
        with redirect_stdout(stdout_buf):
            actual = target_fn(*args)
        passed = actual == expected
    except Exception as e:
        passed = False
        actual = f"Runtime Error: {type(e).__name__}: {e}"

    if not passed:
        all_passed = False

    results.append({
        "index": idx,
        "hidden": hidden,
        "input_preview": "Hidden Verification Case" if hidden else ", ".join(repr(a) for a in args),
        "expected": "***" if hidden else repr(expected),
        "actual": ("Passed" if passed else "Failed") if hidden else repr(actual),
        "passed": passed,
    })

print(json.dumps({
    "ok": True,
    "all_passed": all_passed,
    "results": results,
    "stdout": stdout_buf.getvalue()[:1500],
}))
"""


def run_code_against_tests(
    source_code: str, function_name: str, test_cases: List[Dict[str, Any]], timeout_sec: float = 3.0
) -> Dict[str, Any]:
    """Validates AST and executes user function against test cases in an isolated subprocess."""
    safe, reason = validate_python_ast(source_code)
    if not safe:
        return {"ok": False, "all_passed": False, "error": reason, "results": [], "stdout": ""}

    worker_input = json.dumps({
        "code": source_code,
        "function_name": function_name,
        "test_cases": test_cases,
    })

    try:
        proc = subprocess.run(
            [sys.executable, "-I", "-c", _WORKER_HARNESS],
            input=worker_input,
            text=True,
            capture_output=True,
            timeout=timeout_sec,
        )
    except subprocess.TimeoutExpired:
        return {
            "ok": False,
            "all_passed": False,
            "error": f"Execution timed out after {timeout_sec}s (check for infinite loops).",
            "results": [],
            "stdout": "",
        }

    if proc.returncode != 0 or not proc.stdout.strip():
        return {
            "ok": False,
            "all_passed": False,
            "error": "Sandbox execution failed unexpectedly.",
            "results": [],
            "stdout": proc.stderr[:500],
        }

    return json.loads(proc.stdout)


def _award_programming_badges(db: sqlite3.Connection, user_id: int) -> List[str]:
    solved_count = db.execute(
        "SELECT COUNT(*) AS c FROM programming_progress WHERE user_id = ? AND status = 'completed'",
        (user_id,),
    ).fetchone()["c"]

    candidates = db.execute(
        """
        SELECT a.achievement_id, a.name
        FROM achievements a
        WHERE a.criteria_type = 'prog_solved'
          AND a.criteria_value <= ?
          AND a.achievement_id NOT IN (
              SELECT achievement_id FROM user_achievements WHERE user_id = ?
          )
        ORDER BY a.criteria_value ASC
        """,
        (solved_count, user_id),
    ).fetchall()

    unlocked = []
    for row in candidates:
        db.execute(
            "INSERT OR IGNORE INTO user_achievements (user_id, achievement_id) VALUES (?, ?)",
            (user_id, row["achievement_id"]),
        )
        log_activity(db, user_id, f"Unlocked Code Lab Badge: '{row['name']}'")
        unlocked.append(row["name"])
    return unlocked


def save_code_draft(
    db: sqlite3.Connection, user_id: int, prog_challenge_id: int, code: str
) -> Tuple[bool, str]:
    ch = db.execute(
        "SELECT prog_challenge_id FROM programming_challenges WHERE prog_challenge_id = ? AND is_active = 1",
        (prog_challenge_id,),
    ).fetchone()
    if not ch:
        return False, "Coding trial not found."

    db.execute(
        """
        INSERT INTO programming_progress (user_id, prog_challenge_id, saved_code, updated_at)
        VALUES (?, ?, ?, datetime('now'))
        ON CONFLICT(user_id, prog_challenge_id)
        DO UPDATE SET saved_code = excluded.saved_code, updated_at = datetime('now')
        """,
        (user_id, prog_challenge_id, code[:15000]),
    )
    db.commit()
    return True, "Draft saved to your lab workstation."


def evaluate_and_submit_code(
    db: sqlite3.Connection, user_id: int, prog_challenge_id: int, source_code: str, dry_run: bool = False
) -> Tuple[int, Dict[str, Any]]:
    ch = db.execute(
        "SELECT * FROM programming_challenges WHERE prog_challenge_id = ? AND is_active = 1",
        (prog_challenge_id,),
    ).fetchone()
    if not ch:
        return 404, {"ok": False, "error": "Coding trial not found."}

    test_cases = json.loads(ch["test_cases_json"])
    eval_result = run_code_against_tests(
        source_code, ch["function_name"], test_cases)

    if dry_run:
        return 200, eval_result

    existing = db.execute(
        "SELECT * FROM programming_progress WHERE user_id = ? AND prog_challenge_id = ?",
        (user_id, prog_challenge_id),
    ).fetchone()

    prev_attempts = existing["attempts"] if existing else 0
    already_completed = existing and existing["status"] == "completed"

    if not eval_result.get("ok") or not eval_result.get("all_passed"):
        db.execute(
            """
            INSERT INTO programming_progress (user_id, prog_challenge_id, status, saved_code, attempts, updated_at)
            VALUES (?, ?, 'in_progress', ?, 1, datetime('now'))
            ON CONFLICT(user_id, prog_challenge_id)
            DO UPDATE SET saved_code = excluded.saved_code,
                          attempts = programming_progress.attempts + 1,
                          updated_at = datetime('now')
            """,
            (user_id, prog_challenge_id, source_code[:15000]),
        )
        db.commit()
        return 200, {**eval_result, "submitted": True, "xp_awarded": 0}

    xp_awarded = 0 if already_completed else ch["base_xp"]
    total_attempts = prev_attempts + 1

    db.execute(
        """
        INSERT INTO programming_progress (
            user_id, prog_challenge_id, status, saved_code, attempts, score_awarded, completed_at, updated_at
        )
        VALUES (?, ?, 'completed', ?, 1, ?, datetime('now'), datetime('now'))
        ON CONFLICT(user_id, prog_challenge_id)
        DO UPDATE SET status = 'completed',
                      saved_code = excluded.saved_code,
                      attempts = programming_progress.attempts + 1,
                      score_awarded = CASE WHEN programming_progress.status = 'completed'
                                           THEN programming_progress.score_awarded
                                           ELSE excluded.score_awarded END,
                      completed_at = COALESCE(programming_progress.completed_at, datetime('now')),
                      updated_at = datetime('now')
        """,
        (user_id, prog_challenge_id, source_code[:15000], ch["base_xp"]),
    )

    if xp_awarded > 0:
        db.execute(
            "UPDATE users SET total_xp = total_xp + ? WHERE user_id = ?",
            (xp_awarded, user_id),
        )
        log_activity(
            db, user_id, f"Solved Python Code Lab: '{ch['title']}' (+{xp_awarded} XP)"
        )

    unlocked_badges = _award_programming_badges(db, user_id)
    db.commit()

    user_xp = db.execute(
        "SELECT total_xp FROM users WHERE user_id = ?", (user_id,)
    ).fetchone()["total_xp"]

    return 200, {
        **eval_result,
        "submitted": True,
        "already_completed": already_completed,
        "xp_awarded": xp_awarded,
        "total_xp": user_xp,
        "level": calculate_level(user_xp),
        "attempts": total_attempts,
        "unlocked_badges": unlocked_badges,
        "message": (
            f"All test cases verified! +{xp_awarded} XP credited to your dossier."
            if xp_awarded > 0
            else "All test cases verified! (Trial previously completed.)"
        ),
    }

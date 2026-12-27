import random

from flask import Blueprint, abort, render_template, session
from blueprints.decorators import login_required
from database import get_db
from services.scene_generator import MAX_SEED, build_scene
from services.scene_service import GENERATED_PREFIX, SCENE, get_state

play_bp = Blueprint("play", __name__)

CASES_PER_PAGE = 5
PUZZLES_PER_PAGE = 4


@play_bp.route("/play")
@login_required
def choose():
    """The entry choice: step into a crime scene or just solve puzzles."""
    return render_template("play/choose.html")


@play_bp.route("/crime")
@login_required
def crime_list():
    """A fresh set of generated cases each visit, plus the hand-built Snowfall case."""
    briefs = []
    for _ in range(CASES_PER_PAGE):
        seed = random.randint(1, MAX_SEED)
        scene = build_scene(seed)
        briefs.append({"seed": seed, "title": scene["title"], "location": scene["location"],
                       "briefing": scene["briefing"].split(". Walk the scene")[0] + "."})
    return render_template("crime/list.html", briefs=briefs, snowfall=SCENE)


@play_bp.route("/crime/<int:seed>")
@login_required
def crime_scene(seed: int):
    if seed < 1 or seed > MAX_SEED:
        abort(404)
    scene_id = f"{GENERATED_PREFIX}{seed}"
    state = get_state(get_db(), session["user_id"], scene_id)
    return render_template("scene/walkthrough.html", state=state, scene_id=scene_id, is_generated=True)


@play_bp.route("/series")
@login_required
def series_index():
    """Puzzle series: one family at a time, each trial unlocking the next."""
    from services.puzzle_series import series_overview
    return render_template("play/series.html", families=series_overview(get_db(), session["user_id"]))


@play_bp.route("/play/puzzles")
@login_required
def puzzle_choice():
    """A handful of puzzles to choose from. Solving one can lead into a crime."""
    db = get_db()
    uid = session["user_id"]
    rows = db.execute(
        """
        SELECT ch.challenge_id, ch.title, ch.description, ch.difficulty, ch.base_xp,
               ch.puzzle_type, COALESCE(p.status, 'not_started') AS status
        FROM challenges ch
        JOIN categories cat ON cat.category_id = ch.category_id
        LEFT JOIN progress p ON p.challenge_id = ch.challenge_id AND p.user_id = ?
        WHERE cat.category_name = 'Puzzle Dimension' AND ch.is_active = 1 AND ch.room_id IS NULL
          AND ch.puzzle_type != 'detective_case'
          AND ch.payload_json NOT LIKE '%"series"%'
        """,
        (uid,),
    ).fetchall()
    picks = random.sample(list(rows), min(PUZZLES_PER_PAGE, len(rows)))
    return render_template("play/puzzles.html", puzzles=picks)


@play_bp.route("/puzzle-tab")
@login_required
def puzzle_tab():
    """The Puzzle Tab: every puzzle type, what it is, and how far the player has got."""
    from services.puzzle_catalog import describe
    rows = get_db().execute(
        """
        SELECT ch.puzzle_type, COUNT(*) AS total,
               SUM(CASE WHEN COALESCE(p.status, '') = 'completed' THEN 1 ELSE 0 END) AS solved
        FROM challenges ch
        JOIN categories cat ON cat.category_id = ch.category_id
        LEFT JOIN progress p ON p.challenge_id = ch.challenge_id AND p.user_id = ?
        WHERE cat.category_name = 'Puzzle Dimension' AND ch.is_active = 1
          AND ch.puzzle_type != 'detective_case'
        GROUP BY ch.puzzle_type
        ORDER BY ch.puzzle_type
        """,
        (session["user_id"],),
    ).fetchall()
    types = []
    for r in rows:
        name, blurb = describe(r["puzzle_type"])
        types.append({"key": r["puzzle_type"], "name": name, "blurb": blurb,
                      "total": r["total"], "solved": r["solved"] or 0})
    return render_template("play/tab.html", types=types)


@play_bp.route("/puzzle-tab/<puzzle_type>")
@login_required
def puzzle_type_list(puzzle_type: str):
    """Every puzzle of one type. Series trials are opened from the series page."""
    from services.puzzle_catalog import describe
    rows = get_db().execute(
        """
        SELECT ch.challenge_id, ch.title, ch.description, ch.difficulty, ch.base_xp,
               ch.payload_json, COALESCE(p.status, 'not_started') AS status
        FROM challenges ch
        LEFT JOIN progress p ON p.challenge_id = ch.challenge_id AND p.user_id = ?
        WHERE ch.puzzle_type = ? AND ch.is_active = 1 AND ch.room_id IS NULL
        ORDER BY ch.challenge_id ASC
        """,
        (session["user_id"], puzzle_type),
    ).fetchall()
    if not rows:
        abort(404)
    standalone = [r for r in rows if '"series"' not in r["payload_json"]]
    series = [r for r in rows if '"series"' in r["payload_json"]]
    name, blurb = describe(puzzle_type)
    return render_template("play/type.html", name=name, blurb=blurb,
                           puzzles=standalone, series_count=len(series))

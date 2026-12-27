import random

from flask import Blueprint, abort, render_template, session
from blueprints.decorators import login_required
from database import get_db
from services.scene_generator import MAX_SEED, build_scene
from services.scene_service import GENERATED_PREFIX, SCENE, get_state

play_bp = Blueprint("play", __name__)

CASES_PER_PAGE = 3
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

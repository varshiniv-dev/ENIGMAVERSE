import os
from flask import Flask, render_template, send_from_directory, session
from flask_wtf.csrf import CSRFProtect
from config import Config
from database import close_db, get_db, init_schema
from services.scoring_service import get_level_progress
from seed_programming import seed_programming_challenges
from scripts.seed_data import seed_all

csrf = CSRFProtect()


def create_app(config_class=Config) -> Flask:
    instance_dir = "/tmp/instance" if os.environ.get("VERCEL") else None
    app = Flask(__name__, instance_relative_config=True,
                instance_path=instance_dir)
    app.config.from_object(config_class)

    os.makedirs(app.instance_path, exist_ok=True)
    csrf.init_app(app)
    from services.doc_highlights import highlight_html
    app.jinja_env.filters["highlight"] = highlight_html
    from services.art import evidence_image_url, photo_art, portrait_svg
    from services.art import portrait_for
    app.jinja_env.filters["portrait"] = portrait_for
    app.jinja_env.filters["photo_art"] = photo_art
    app.jinja_env.globals["evidence_image_url"] = evidence_image_url
    app.teardown_appcontext(close_db)

    with app.app_context():
        db = get_db()
        init_schema(db)
        has_categories = db.execute(
            "SELECT COUNT(*) AS c FROM categories").fetchone()["c"]
        if has_categories == 0:
            seed_all(db)
        seed_programming_challenges(db)
        from scripts.seed_data import seed_new_cases
        seed_new_cases(db)
        from scripts.seed_data import seed_puzzle_series
        seed_puzzle_series(db)
        from scripts.seed_data import seed_second_vault
        seed_second_vault(db)

    from blueprints.admin.routes import admin_bp
    from blueprints.auth.routes import auth_bp
    from blueprints.game.routes import game_bp
    from blueprints.journal.routes import journal_bp
    from blueprints.scene.routes import scene_bp
    from blueprints.play.routes import play_bp
    from blueprints.board.routes import board_bp
    from blueprints.pwa.routes import pwa_bp
    from blueprints.main.routes import main_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(game_bp)
    app.register_blueprint(journal_bp)
    app.register_blueprint(scene_bp)
    app.register_blueprint(play_bp)
    app.register_blueprint(board_bp)
    app.register_blueprint(pwa_bp)
    app.register_blueprint(admin_bp)

    @app.context_processor
    def inject_user_context():
        user_id = session.get("user_id")
        if not user_id:
            return {"current_user": None, "level_info": None}
        db = get_db()
        row = db.execute(
            "SELECT user_id, full_name, username, email, role, account_status, total_xp, created_at FROM users WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        if not row or row["account_status"] != "active":
            session.clear()
            return {"current_user": None, "level_info": None}
        user_dict = dict(row)
        return {
            "current_user": user_dict,
            "level_info": get_level_progress(user_dict["total_xp"]),
        }

    @app.route("/version")
    def version():
        """Shows which build is running, so a deployment can be checked in one click."""
        return {"app": "ENIGMAVERSE", "version": "v20", "features": [
            "choose-your-path", "generated-crime-scenes", "field-journal",
            "walkthrough-scene", "daily-puzzle"]}

    @app.route("/manifest.json")
    def manifest():
        return send_from_directory(
            app.root_path, "manifest.json", mimetype="application/manifest+json"
        )

    @app.route("/.well-known/assetlinks.json")
    def asset_links():
        """Android app verification. The browser bar is hidden only when this file matches the app."""
        return send_from_directory(
            os.path.join(app.static_folder, ".well-known"), "assetlinks.json", mimetype="application/json"
        )

    @app.route("/service-worker.js")
    def service_worker():
        resp = send_from_directory(
            app.root_path, "service-worker.js", mimetype="application/javascript"
        )
        resp.headers["Service-Worker-Allowed"] = "/"
        resp.headers["Cache-Control"] = "no-cache"
        return resp

    @app.errorhandler(400)
    def bad_request(e):
        return render_template("errors/403.html"), 400

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template("errors/500.html"), 500

    return app


# Top-level app object: Vercel finds the Flask app by reading this line.
app = create_app()


if __name__ == "__main__":
    is_debug = os.environ.get("FLASK_ENV") != "production"
    app.run(debug=is_debug, host="127.0.0.1", port=5000)
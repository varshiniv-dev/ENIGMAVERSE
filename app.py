import os

from flask import Flask, render_template, send_from_directory, session
from flask_wtf.csrf import CSRFProtect

from config import Config
from database import close_db, get_db, init_schema
from scripts.seed_data import seed_all
from seed_programming import seed_programming_challenges
from services.scoring_service import get_level_progress


csrf = CSRFProtect()


def create_app(config_class=Config) -> Flask:
    """Create and configure the EnigmaVerse Flask application."""

    instance_dir = "/tmp/instance" if os.environ.get("VERCEL") else None

    app = Flask(
        __name__,
        instance_relative_config=True,
        instance_path=instance_dir,
    )

    app.config.from_object(config_class)

    os.makedirs(app.instance_path, exist_ok=True)

    csrf.init_app(app)
    app.teardown_appcontext(close_db)

    with app.app_context():
        db = get_db()
        init_schema(db)

        category_count = db.execute(
            "SELECT COUNT(*) AS count FROM categories"
        ).fetchone()["count"]

        if category_count == 0:
            seed_all(db)

        seed_programming_challenges(db)

    from blueprints.admin.routes import admin_bp
    from blueprints.auth.routes import auth_bp
    from blueprints.game.routes import game_bp
    from blueprints.main.routes import main_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(game_bp)
    app.register_blueprint(admin_bp)

    @app.context_processor
    def inject_user_context():
        user_id = session.get("user_id")

        if not user_id:
            return {
                "current_user": None,
                "level_info": None,
            }

        db = get_db()

        row = db.execute(
            """
            SELECT
                user_id,
                full_name,
                username,
                email,
                role,
                account_status,
                total_xp,
                created_at
            FROM users
            WHERE user_id = ?
            """,
            (user_id,),
        ).fetchone()

        if row is None or row["account_status"] != "active":
            session.clear()

            return {
                "current_user": None,
                "level_info": None,
            }

        user_data = dict(row)

        return {
            "current_user": user_data,
            "level_info": get_level_progress(user_data["total_xp"]),
        }

    @app.route("/manifest.json")
    def manifest():
        return send_from_directory(
            app.root_path,
            "manifest.json",
            mimetype="application/manifest+json",
        )

    @app.route("/service-worker.js")
    def service_worker():
        return send_from_directory(
            app.root_path,
            "service-worker.js",
            mimetype="application/javascript",
        )

    @app.errorhandler(400)
    def bad_request(error):
        return render_template("errors/403.html"), 400

    @app.errorhandler(403)
    def forbidden(error):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(error):
        return render_template("errors/500.html"), 500

    return app


# One application instance for Vercel and WSGI.
app = create_app()


if __name__ == "__main__":
    is_debug = os.environ.get("FLASK_ENV") != "production"

    app.run(
        debug=is_debug,
        host="127.0.0.1",
        port=5000,
    )

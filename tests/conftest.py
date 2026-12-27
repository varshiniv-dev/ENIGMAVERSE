from seed_programming import seed_programming_challenges
from services.auth_service import register_user
from scripts.seed_data import seed_all
from database import get_db
from config import Config
from app import create_app
import os
import sys
import tempfile
import pytest

sys.path.insert(0, os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")))


@pytest.fixture
def app():
    from database import reset_postgres_schema
    reset_postgres_schema()
    db_fd, db_path = tempfile.mkstemp(suffix=".db")

    class TempTestConfig(Config):
        TESTING = True
        WTF_CSRF_ENABLED = False
        DATABASE_PATH = db_path

    application = create_app(TempTestConfig)
    with application.app_context():
        db = get_db()
        seed_all(db)
        seed_programming_challenges(db)
        register_user(db, "Test Agent", "agent_one",
                      "agent1@test.local", "Secret123", role="player")
        register_user(db, "Chief Director", "admin_boss",
                      "admin@test.local", "AdminPass123", role="admin")

    yield application

    os.close(db_fd)
    if os.path.exists(db_path):
        os.unlink(db_path)


@pytest.fixture
def client(app):
    return app.test_client()

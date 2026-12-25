import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get(
        "SECRET_KEY", "enigmaverse-dev-secret-change-me")
    WTF_CSRF_ENABLED = True
    DATABASE_PATH = (
        "/tmp/enigmaverse.db"
        if os.environ.get("VERCEL")
        else os.environ.get("DATABASE_PATH", os.path.join(BASE_DIR, "instance", "enigmaverse.db"))
    )


class TestConfig(Config):
    TESTING = True
    WTF_CSRF_ENABLED = False
    DATABASE_PATH = ":memory:"

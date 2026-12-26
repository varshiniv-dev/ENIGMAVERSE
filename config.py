import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


IS_PRODUCTION = bool(os.environ.get("VERCEL")) or os.environ.get("FLASK_ENV") == "production"

_dev_secret = "enigmaverse-dev-secret-change-me"
SECRET_KEY_VALUE = os.environ.get("SECRET_KEY", "")
if IS_PRODUCTION and not SECRET_KEY_VALUE:
    raise RuntimeError(
        "SECRET_KEY environment variable must be set in production.")


class Config:
    SECRET_KEY = SECRET_KEY_VALUE or _dev_secret
    WTF_CSRF_ENABLED = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = IS_PRODUCTION
    DATABASE_PATH = (
        "/tmp/enigmaverse.db"
        if os.environ.get("VERCEL")
        else os.environ.get("DATABASE_PATH", os.path.join(BASE_DIR, "instance", "enigmaverse.db"))
    )


class TestConfig(Config):
    TESTING = True
    WTF_CSRF_ENABLED = False
    DATABASE_PATH = ":memory:"

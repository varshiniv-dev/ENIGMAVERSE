import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
IS_VERCEL = bool(os.environ.get("VERCEL"))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY")

    if not SECRET_KEY:
        if IS_VERCEL:
            raise RuntimeError("SECRET_KEY environment variable is required.")
        SECRET_KEY = "enigmaverse-local-development-key"

    WTF_CSRF_ENABLED = True

    # Local SQLite path. Persistent cloud database support is configured
    # separately so Vercel does not silently rely on temporary SQLite storage.
    DATABASE_PATH = os.environ.get(
        "DATABASE_PATH",
        os.path.join(BASE_DIR, "instance", "enigmaverse.db"),
    )

    TURSO_DATABASE_URL = os.environ.get("TURSO_DATABASE_URL")
    TURSO_AUTH_TOKEN = os.environ.get("TURSO_AUTH_TOKEN")


class TestConfig(Config):
    TESTING = True
    WTF_CSRF_ENABLED = False
    DATABASE_PATH = ":memory:"

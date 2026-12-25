from database import create_connection, init_schema
from config import Config
import os
import sys

sys.path.insert(0, os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")))


def main():
    conn = create_connection(Config.DATABASE_PATH)
    init_schema(conn)
    conn.close()
    print(f"[OK] EnigmaVerse schema initialized at: {Config.DATABASE_PATH}")


if __name__ == "__main__":
    main()

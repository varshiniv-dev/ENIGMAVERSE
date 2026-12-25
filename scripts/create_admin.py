from services.auth_service import register_user, validate_registration
from database import create_connection, init_schema
from config import Config
import getpass
import os
import sys

sys.path.insert(0, os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")))


def main():
    conn = create_connection(Config.DATABASE_PATH)
    init_schema(conn)

    # Support non-interactive env vars for automated setup, or interactive prompt
    full_name = os.environ.get("ADMIN_FULL_NAME") or input(
        "Admin Full Name: ").strip()
    username = os.environ.get("ADMIN_USERNAME") or input(
        "Admin Username: ").strip()
    email = os.environ.get("ADMIN_EMAIL") or input("Admin Email: ").strip()
    password = os.environ.get(
        "ADMIN_PASSWORD") or getpass.getpass("Admin Password: ")
    confirm = password if os.environ.get(
        "ADMIN_PASSWORD") else getpass.getpass("Confirm Password: ")

    errors = validate_registration(
        full_name, username, email, password, confirm)
    if errors:
        for err in errors:
            print(f"[ERROR] {err}")
        conn.close()
        sys.exit(1)

    ok, result = register_user(
        conn, full_name, username, email, password, role="admin")
    conn.close()
    if ok:
        print(
            f"[OK] Administrator '{username}' created with user_id={result}.")
    else:
        print(f"[INFO] {result}")


if __name__ == "__main__":
    main()

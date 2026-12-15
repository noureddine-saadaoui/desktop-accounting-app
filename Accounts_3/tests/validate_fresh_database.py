"""Verify first-run initialization and reopening of a new temporary SQLite file."""
import os
import secrets
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch


def main():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    with TemporaryDirectory(prefix="accounting-fresh-") as directory:
        expected = (Path(directory) / "accounting.db").resolve()

        def isolate(event, args):
            if event in {
                "socket.connect", "socket.getaddrinfo", "socket.gethostbyname",
                "socket.gethostbyaddr", "socket.getnameinfo", "socket.sendto",
                "socket.sendmsg",
            }:
                raise RuntimeError("Network is disabled during fresh database validation")
            if event == "sqlite3.connect" and Path(os.fsdecode(args[0])).resolve() != expected:
                raise RuntimeError("Only the new temporary database may be opened")

        sys.addaudithook(isolate)
        from sqlalchemy import inspect, text
        from sqlalchemy.orm import Session
        from app_paths import database_path, database_engine
        from database.models import Customer, Transaction
        from database.users import User, Role, Permission, init_db

        password = secrets.token_urlsafe(24)
        with patch.dict(os.environ, {
            "APP_DATA_DIR": directory,
            "APP_ADMIN_USERNAME": "fresh-demo-admin",
            "APP_ADMIN_PASSWORD": password,
            "APP_ADMIN_FULL_NAME": "Synthetic User",
            "APP_ADMIN_EMAIL": "demo@example.invalid",
        }):
            path = database_path()
            if path != expected or path.exists():
                raise RuntimeError("Expected a new temporary SQLite database")
            engine = database_engine(path)
            try:
                init_db(engine)
            finally:
                engine.dispose()

            if not path.is_file():
                raise RuntimeError("First run did not create the database")
            engine = database_engine(path)
            try:
                tables = set(inspect(engine).get_table_names())
                if not {"users", "roles", "permissions", "products", "customers",
                        "transactions", "transaction_items", "audit_logs"} <= tables:
                    raise RuntimeError("First-run schema is incomplete")
                with Session(engine) as session:
                    user = session.query(User).one()
                    if not user.check_password(password):
                        raise RuntimeError("New administrator failed password verification")
                    if session.query(Role).count() != 3 or session.query(Permission).count() != 8:
                        raise RuntimeError("Bootstrap roles or permissions are missing")
                    if session.query(Customer).count() or session.query(Transaction).count():
                        raise RuntimeError("New database contains unexpected records")
                    if session.execute(text("PRAGMA integrity_check")).scalar_one() != "ok":
                        raise RuntimeError("SQLite integrity check failed")
            finally:
                engine.dispose()
    print("Fresh temporary SQLite database initialized, reopened and integrity checked.")


if __name__ == "__main__":
    main()

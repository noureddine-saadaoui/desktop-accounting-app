from PyQt5.QtWidgets import QApplication, QMessageBox
from PyQt5.QtCore import Qt
import sys
import os
import secrets
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from database.users import init_db, User
from gui.main_window import MainWindow
from app_paths import resource_path, data_directory, database_path, database_engine


def load_style(app):
    style_path = resource_path("gui", "style.qss")
    app.setStyleSheet(style_path.read_text(encoding="utf-8"))


def main():
    engine = None
    try:
        app = QApplication(sys.argv)
        app.setLayoutDirection(Qt.RightToLeft)

        # Resolve the per-user data directory before reading local configuration.
        directory = data_directory()
        directory.mkdir(parents=True, exist_ok=True)
        db_path = database_path()
        load_dotenv(directory / ".env", override=False)
        if not getattr(sys, "frozen", False):
            load_dotenv(resource_path(".env"), override=False)

        # Do not load or copy the historical database from the source/bundle.
        engine = database_engine(db_path)
        if not db_path.exists():
            init_db(engine)

        load_style(app)
        window = MainWindow(engine=engine)
        window.show()
        return app.exec_()
    except FileNotFoundError as error:
        QMessageBox.critical(None, "خطأ", f"ملف مفقود: {error}")
        return 1
    except Exception as error:
        QMessageBox.critical(None, "خطأ", f"حدث خطأ أثناء تشغيل البرنامج: {error}")
        return 1
    finally:
        if engine is not None:
            engine.dispose()


def packaged_smoke_test():
    """Exercise Qt resources and schema with synthetic data; no persistent DB or .env."""
    os.environ["QT_QPA_PLATFORM"] = "offscreen"
    os.environ["MPLBACKEND"] = "Agg"
    app = QApplication([sys.argv[0]])
    app.setLayoutDirection(Qt.RightToLeft)
    load_style(app)
    engine = create_engine("sqlite:///:memory:")
    password = secrets.token_urlsafe(24)
    os.environ.update({
        "APP_ADMIN_USERNAME": "package-smoke-test",
        "APP_ADMIN_PASSWORD": password,
        "APP_ADMIN_FULL_NAME": "Synthetic User",
        "APP_ADMIN_EMAIL": "demo@example.invalid",
    })
    try:
        init_db(engine)
        with Session(engine) as session:
            user = session.query(User).one()
            if not user.check_password(password) or not app.styleSheet():
                return 1
        return 0
    finally:
        engine.dispose()


if __name__ == "__main__":
    if "--smoke-test" in sys.argv:
        sys.exit(packaged_smoke_test())
    sys.exit(main())

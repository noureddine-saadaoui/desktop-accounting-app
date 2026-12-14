"""Isolated smoke tests. Run inside Accounts_3 with dependencies installed."""
import os
import secrets
import sqlite3
import sys
import unittest
from unittest.mock import patch

os.environ["QT_QPA_PLATFORM"] = "offscreen"
os.environ["MPLBACKEND"] = "Agg"

def isolate(event, args):
    if event in {"socket.connect", "socket.getaddrinfo", "socket.gethostbyname",
                 "socket.gethostbyaddr", "socket.sendto", "socket.sendmsg"}:
        raise RuntimeError("Network is disabled in smoke tests")
    if event == "sqlite3.connect" and str(args[0]) != ":memory:":
        raise RuntimeError("Only in-memory SQLite is allowed in smoke tests")

sys.addaudithook(isolate)

from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import Session
from database.models import Customer, Product, Transaction, TransactionItem, TransactionType
from database.users import User, Role, Permission, init_db
from database.audit import AuditSystem

class AccountingSmokeTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")
        self.addCleanup(self.engine.dispose)
        self.password = secrets.token_urlsafe(24)
        self.bootstrap = patch.dict(os.environ, {
            "APP_ADMIN_USERNAME": "smoke-test-admin",
            "APP_ADMIN_PASSWORD": self.password,
            "APP_ADMIN_FULL_NAME": "Synthetic User",
            "APP_ADMIN_EMAIL": "demo@example.invalid",
        })
        self.bootstrap.start()
        self.addCleanup(self.bootstrap.stop)

    def test_schema_and_bootstrap(self):
        init_db(self.engine)
        tables = set(inspect(self.engine).get_table_names())
        self.assertTrue({"users", "roles", "permissions", "products",
                         "customers", "transactions", "transaction_items", "audit_logs"} <= tables)
        with Session(self.engine) as session:
            self.assertEqual(session.query(User).count(), 1)
            self.assertEqual(session.query(Role).count(), 3)
            self.assertEqual(session.query(Permission).count(), 8)

    def test_password_is_hashed_and_verified(self):
        init_db(self.engine)
        with Session(self.engine) as session:
            user = session.query(User).one()
            self.assertNotEqual(user.password_hash, self.password)
            self.assertTrue(user.check_password(self.password))
            self.assertFalse(user.check_password("incorrect-test-value"))
            self.assertEqual(len(user.roles), 1)
            self.assertEqual(len(user.roles[0].permissions), 8)

    def test_invalid_bootstrap_does_not_create_tables(self):
        with patch.dict(os.environ, {"APP_ADMIN_PASSWORD": ""}):
            with self.assertRaises(ValueError):
                init_db(self.engine)
        self.assertEqual(inspect(self.engine).get_table_names(), [])

    def test_transaction_relationships(self):
        init_db(self.engine)
        with Session(self.engine) as session:
            customer = Customer(name="Synthetic customer")
            product = Product(name="Synthetic item", purchase_price=10, sale_price=15, quantity=4)
            transaction = Transaction(type=TransactionType.SALE, total_amount=30, customer=customer)
            transaction.items.append(TransactionItem(product=product, quantity=2, price=15))
            session.add(transaction)
            session.commit()
            saved = session.query(Transaction).one()
            self.assertEqual(saved.customer.name, "Synthetic customer")
            self.assertEqual(saved.items[0].quantity, 2)
            self.assertEqual(saved.items[0].product.name, "Synthetic item")

    def test_audit_log_round_trip(self):
        init_db(self.engine)
        with Session(self.engine) as session:
            user_id = session.query(User).one().id
        system = AuditSystem(self.engine)
        system.log_action(user_id, "test", "products", 1, "synthetic")
        events = system.get_user_actions(user_id)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0].action, "test")

    def test_headless_gui_imports_and_placeholder_widgets(self):
        from PyQt5.QtWidgets import QApplication, QLabel
        from gui.main_window import MainWindow
        from gui.dashboard import DashboardWidget
        from gui.advanced_reports import AdvancedAnalyticsWidget
        app = QApplication.instance() or QApplication([])
        self.assertIsNotNone(MainWindow)
        widgets = [DashboardWidget(self.engine), AdvancedAnalyticsWidget(self.engine)]
        for widget in widgets:
            self.assertTrue(widget.findChildren(QLabel))
            widget.close()

class PackagingPathTests(unittest.TestCase):
    def test_resource_path_locates_stylesheet(self):
        from app_paths import resource_path
        self.assertTrue(resource_path("gui", "style.qss").is_file())

    def test_data_directory_and_database_engine_are_separate(self):
        from app_paths import data_directory, database_path, database_engine, resource_path
        from pathlib import Path
        import tempfile
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {"APP_DATA_DIR": directory}):
            self.assertEqual(data_directory(), Path(directory).resolve())
            path = database_path()
            self.assertEqual(path.name, "accounting.db")
            self.assertNotEqual(path.parent, resource_path())
            engine = database_engine(path)
            try:
                self.assertEqual(Path(engine.url.database), path)
                self.assertFalse(path.exists())
            finally:
                engine.dispose()

    def test_source_directory_cannot_be_data_directory(self):
        from app_paths import resource_path, database_path
        with patch.dict(os.environ, {"APP_DATA_DIR": str(resource_path())}):
            with self.assertRaises(ValueError):
                database_path()

    def test_explicit_missing_font_is_rejected(self):
        from app_paths import arabic_font_path
        from pathlib import Path
        import tempfile
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {"APP_ARABIC_FONT": str(Path(directory) / "missing.ttf")}):
            with self.assertRaises(FileNotFoundError):
                arabic_font_path()


if __name__ == "__main__":
    unittest.main(verbosity=2)

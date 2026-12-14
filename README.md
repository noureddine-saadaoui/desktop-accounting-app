# Accounting Desktop Application

Educational Arabic-language, right-to-left desktop business-management prototype built with Python, PyQt5, SQLAlchemy and SQLite. It demonstrates a relational model and several user-interface workflows, not certified accounting software.

## Implemented modules and limitations

| Module | Scope and evidence |
| --- | --- |
| Sales and purchasing | Product selection, quantities, totals, transaction records and stock logic in `gui/sales.py` and `gui/purchases.py`. Barcode handlers and print methods are placeholders; invoice printing is not complete. |
| Inventory and contacts | Product/customer/supplier management, search and contact Excel export in `gui/inventory.py` and `gui/contacts.py`. |
| Finance and accounting | Income/expense records and report routines in `gui/finance.py` and `gui/accounting.py`. Financial accuracy has not been independently validated. |
| Reports and invoices | PDF/Excel/report generation code exists in `gui/reports.py`, `gui/invoice_printer.py` and `gui/smart_reports.py`; end-to-end export and printing are not verified. |
| User accounts and audit | Role/permission models, hashed passwords, login dialogs and audit log routines in `database/users.py`, `database/audit.py` and `gui/login.py`. Complete authorization coverage is not established. |
| Backup and notifications | Local backup/restore routines and notification/alert code exist, but restore and monitoring are not validated. |
| Dashboard / advanced analytics | `gui/dashboard.py` and `gui/advanced_reports.py` are placeholder widgets. Do not treat them as completed dashboards. |

## Architecture

```mermaid
flowchart TD
    A["main.py: QApplication, local DB configuration"] --> W["MainWindow / login and PyQt5 widgets"]
    W --> G["Sales, purchases, inventory, finance, reports, contacts"]
    W --> U["User and audit modules"]
    G --> S["SQLAlchemy sessions and models"]
    U --> S
    S --> DB[("Local SQLite accounting.db")]
    G -. "report routines" .-> R["ReportLab / XlsxWriter / Matplotlib"]
```

```text
Accounts_3/
  main.py               desktop entry point
  database/             models, users, roles, audit
  gui/                  PyQt5 widgets, reports, QSS style
  tests/                isolated smoke tests
  requirements.txt      runtime dependencies
  requirements-build.txt optional packaging dependency
  accounting.spec       existing PyInstaller configuration (not validated)
  .env.example          first-run configuration template
```

## Installation and safe demo

Use Python 3.11 in a fresh virtual environment from the repository root.

```bash
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -r Accounts_3/requirements.txt
python -m pip check
```

For a fresh demo, copy `Accounts_3` to a separate local folder, excluding the original SQLite database, .env and generated caches. Do not delete or overwrite the existing database. For example:

```bash
python -c "import shutil; shutil.copytree('Accounts_3', '../accounting-demo', ignore=shutil.ignore_patterns('accounting.db', '.env', '__pycache__', 'build', 'dist'))"
```

In that demo folder, copy `.env.example` to `.env` and set a unique local administrator username and a new password of at least 12 characters. Optional profile values may be fictitious. Never commit the .env. Run `python ../accounting-demo/main.py` from the repository root with the virtual environment active. The first-run initializer creates the demo database and an administrator; existing databases are not reinitialized. Remove bootstrap credentials from the environment after successful setup.

## Isolated smoke tests

```bash
cd Accounts_3
python -m unittest discover -s tests -v
```

These tests exercise first-run schema/bootstrap, password hashing and verification, transaction relationships, audit logging, and headless import/display of placeholder widgets. They use synthetic records and in-memory SQLite, not the versioned database. The GitHub Actions workflow runs on the desktop security branch with Python 3.11; review the actual job result under [Actions](https://github.com/noureddine-saadaoui/pythonApp/actions).

These tests do not prove production accounting accuracy, complete GUI workflows, backup/restore correctness, printing, or authorization security.

## Packaging and data protection

PyInstaller is optional. The existing `accounting.spec` currently includes the SQLite database as a bundled resource. Do **not** build or distribute it with original data; review the spec and rebuild with dummy data only after backup and explicit approval. The prior generated build artifacts were removed; the original database remains unchanged. Use only fictitious data for portfolio screenshots.

# Accounting Desktop Application

Educational Arabic-language, right-to-left desktop business-management prototype built with Python, PyQt5, SQLAlchemy and SQLite. It demonstrates a relational model and several user-interface workflows, not certified accounting software.

## Portfolio scope

A secondary software engineering project demonstrating desktop application architecture, relational data models, local data protection and repeatable Windows packaging. This is not an embedded or robotics project; it complements the [IoT monitoring platform](https://github.com/noureddine-saadaoui/IOT_project) by demonstrating Python application engineering and offline testing.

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
  accounting.spec       Windows PyInstaller 6 configuration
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

The application now stores its working database in a per-user writable directory, not beside the source or executable. On Windows the default is `%LOCALAPPDATA%/AccountingDesktop/accounting.db`; on Linux it is under `$XDG_DATA_HOME` (or `~/.local/share`), and on macOS under `~/Library/Application Support`. Set `APP_DATA_DIR` in the process environment before launching to choose a different directory; it must not be the application source or bundle directory. The backed-up historical `Accounts_3/accounting.db` is no longer tracked on this branch and is never opened or migrated automatically. The rewritten branch histories were synchronized privately after the offline backups and local cleanup. This does not establish that earlier remote caches, old clones or forks are clear of historical records.

For a disposable source demo, choose an empty, separate local data directory using `APP_DATA_DIR` before launching. Place a local .env in that directory (or, for source development only, beside main.py). Use .env.example as a template and set a unique local administrator username and a new password of at least 12 characters. Optional profile values may be fictitious. Never commit the .env or SQLite files.

Run `python Accounts_3/main.py` from the repository root with the virtual environment active. The first-run initializer creates a new SQLite database and an administrator; existing databases are not reinitialized. For a portfolio demonstration, enter fictitious contact and product records only. If you need historical data, keep the private backup separate, and manually restore a reviewed copy to the persistent directory while the application is closed. Never overwrite another database without a backup. Remove bootstrap credentials from the environment after successful setup.

## Isolated smoke tests

```bash
cd Accounts_3
python -m unittest discover -s tests -v
python tests/validate_fresh_database.py
```

These tests exercise first-run schema/bootstrap, password hashing and verification, transaction relationships, audit logging, and headless import/display of placeholder widgets. They use synthetic records and in-memory SQLite, not historical data. The separate fresh-database check initializes an empty SQLite file in an isolated temporary directory, closes and reopens it, verifies schema, synthetic administrator and integrity, then removes the temporary directory. CI also checks the historical file is absent from checkout and ignored by Git. The workflow is prepared for future pushes and pull requests targeting `main`. **Verified post-history-synchronization CI:** [run 49654039589](https://github.com/noureddine-saadaoui/pythonApp/actions/runs/49654039589) succeeded on application commit `926134bd8d4e1bf7c3e5ccad09a3e06d01d6ade4`. The Ubuntu smoke job and the Windows packaging job passed under Python 3.11: dependency checks, isolated tests, fresh temporary SQLite initialization, PyInstaller build, bundle database/dotenv exclusion and the packaged smoke test. This evidence applies to that exact commit; it is not a complete GUI or accounting validation.

These tests do not prove production accounting accuracy, complete GUI workflows, backup/restore correctness, printing, or authorization security.

## Packaging and data protection

The PyInstaller 6 spec builds a one-directory Windows bundle and includes only the QSS stylesheet as application data. Icons use Qt standard resources; PDF routines use an installed Arabic-capable font (optionally configure `APP_ARABIC_FONT` locally) rather than shipping an unlicensed font. No historical database or .env is packaged.

```powershell
cd Accounts_3
python -m pip install -r requirements-build.txt
python -m PyInstaller --clean --noconfirm accounting.spec
```

Run `dist/AccountingDesktop/AccountingDesktop.exe` from the resulting complete directory. CI verifies the executable and stylesheet, checks the bundle for database/dotenv files and runs `--smoke-test` with synthetic in-memory data. No release artifact is uploaded. Real printing, financial accuracy, full GUI workflows and restore correctness are still unverified. Use only fictitious data for portfolio screenshots.

## Integration and publication status

`security/harden-desktop` is the selected candidate for integration into `main`. Review the pull request and its current checks before merging. The repository remains private pending review of residual historical references, personal metadata, binary resources and third-party rights. Any later demonstration must use a fresh data directory and fictitious records; do not publish a historical database, bootstrap password, private backup or executable artifact containing local data.

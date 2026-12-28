# Desktop Accounting Application

Arabic, right-to-left desktop application for small-business management: sales, purchases, stock, contacts and user accounts. Built with Python, PyQt5, SQLAlchemy and SQLite.

Educational prototype. It is not certified accounting software, and its financial results have not been independently checked.

![Stock screen in Arabic with fictitious products](docs/images/inventory.png)

*Stock screen with fictitious products.*

## Features

| Module | Status |
| --- | --- |
| Stock, customers and suppliers | Implemented; the stock and contact screens open with synthetic data |
| Sales and purchases | Implemented; barcode scanning and invoice printing are placeholders |
| Income, expenses and financial reports | Implemented; results not validated |
| Users, roles and hashed passwords | Implemented; password hashing is tested |
| Audit log | Recording is tested; export fails (see limitations) |
| Backup and restore | Implemented; restore not validated |
| Dashboard and advanced analytics | Not implemented (placeholder screens) |

## Architecture

```mermaid
flowchart TD
    A["main.py: configuration and first start"] --> W["Login and main window (PyQt5)"]
    W --> G["Sales, purchases, stock, finance, contacts, reports"]
    W --> U["Users, roles and audit"]
    G --> S["SQLAlchemy models"]
    U --> S
    S --> DB[("SQLite, per-user folder")]
    G -.-> R["PDF and Excel export (not fully verified)"]
```

```text
Accounts_3/
  main.py            entry point
  app_paths.py       per-user data folder
  database/          models, users, audit
  gui/               PyQt5 screens and stylesheet
  tests/             offline tests
  accounting.spec    Windows packaging (PyInstaller)
```

## Run it locally

Requires Python 3.11.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .\.venv\Scripts\Activate.ps1
python -m pip install -r Accounts_3/requirements.txt
```

1. Copy `Accounts_3/.env.example` to `Accounts_3/.env`.
2. Set an administrator name and a new password of at least 12 characters.
3. Run `python Accounts_3/main.py`.

The first start creates an empty database in a per-user folder, outside the source code: `%LOCALAPPDATA%\AccountingDesktop` on Windows, `~/.local/share` on Linux, `~/Library/Application Support` on macOS. Set `APP_DATA_DIR` to use another folder. Remove the initial password from `.env` afterwards, use fictitious data for demonstrations, and never commit `.env` or a database file.

## Tests

```bash
cd Accounts_3
python -m unittest discover -s tests -v
python tests/validate_fresh_database.py
```

Ten tests cover the database schema, first start, password hashing, transaction relationships, the audit log and the loading of the interface. They use synthetic data only. The second script creates and checks a new database in a temporary folder.

GitHub Actions runs these checks on Linux, then builds the Windows application and starts it in a smoke test. Complete user workflows, printing and restore are not tested.

## Windows package

```powershell
cd Accounts_3
python -m pip install -r requirements-build.txt
python -m PyInstaller --clean --noconfirm accounting.spec
```

The program is created in `dist/AccountingDesktop/`. No binary is published in this repository.

## Known limitations

- Exporting the audit log, opening advanced reports and one of the smart alerts fail because of missing imports.
- Amounts are stored as floating-point numbers, which can cause rounding errors. A decimal type is needed for real accounting.
- Dependencies use version ranges, so two installations can differ.

## Licence

GPL-3.0-only for the original code. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for the dependencies.

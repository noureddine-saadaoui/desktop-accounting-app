# Python accounting desktop prototype

Student desktop business-management prototype based on PyQt5, SQLAlchemy and SQLite.
Implemented modules include sales, purchases, inventory, contacts and reporting.
Some reporting and printing features remain incomplete.

## Local setup

- Create and activate a fresh virtual environment.
- Run `pip install -r Accounts_3/requirements.txt` in the repository root.
- Back up the existing database before any changes. If it is kept locally, the
  existing accounts and records remain unchanged. Change any previous default
  administrator password through the application's user management interface.
- For a fresh demo database, use a separate local copy without an existing
  database. Copy `Accounts_3/.env.example` to `Accounts_3/.env`.
  Supply a new unique administrator username and a password of at least
  12 characters. Optional name and email can be configured locally.
- Start with `python Accounts_3/main.py`. The administrator is created only
  during initialization of a new database. No default password is embedded.
- Remove the first-run credentials from the local environment after successful initialization.

Generated PyInstaller build artifacts and Python bytecode caches have been
removed from this security branch. Source files, the existing SQLite database,
the QSS resources and the PyInstaller spec remain unchanged.
The ignore rules prevent new accidental additions.

## Optional packaging

The build dependency is separate from the runtime dependencies. To regenerate
the desktop package in an isolated local environment (after functional validation):

```bash
cd Accounts_3
python -m pip install -r requirements-build.txt
python -m PyInstaller accounting.spec
```

The generated build and distribution folders are ignored. Packaging has not
been verified here; check missing assets and runtime dependencies locally.
Use fictitious data for portfolio screenshots; do not publish actual client
data or login details. A full functional desktop test is still required.

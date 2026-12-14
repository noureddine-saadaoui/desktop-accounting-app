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

No database, source folder or compilation artifact has been removed by this
security branch. The ignore rules prevent new accidental additions.
Use fictitious data for portfolio screenshots; do not publish actual client
data or login details. A full functional desktop test is still required.

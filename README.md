# SecureBank Management System

A Python desktop banking-management **educational prototype** built with Tkinter and MySQL. The GUI supports administrator sign-in, account registration and search, account deletion, deposits, withdrawals, and transaction history.

> **Security and scope warning:** This is a student/learning project, not production banking software. It has not been security-audited or validated for financial use. Use synthetic data only. Do not connect it to real customer accounts, payment networks, or production funds.

## Features

- Tkinter desktop dashboard
- MySQL persistence for accounts and transaction history
- Create, search, list, and delete demo accounts
- Record deposits and withdrawals
- Parameterized SQL queries
- Environment-based database and administrator configuration
- `Decimal` arithmetic for money calculations
- Row locking and commit/rollback around demo transactions
- Input validation for amounts, transaction types, and database identifiers

## Tech stack

- Python 3.10+
- Tkinter
- MySQL Server
- `mysql-connector-python`
- `python-dotenv`

## Project structure

```text
securebank/
├── banking_system.py
├── banking_core.py
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml
├── .env.example
├── .gitignore
├── database/
│   └── schema.sql
├── docs/
│   ├── SECURITY.md
│   └── LEGACY_REVIEW.md
├── tests/
│   └── test_banking_core.py
└── .github/workflows/tests.yml
```

## Setup (Windows PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```

Set `DB_PASSWORD` to your local MySQL password and set a strong, unique `BANK_ADMIN_PASSWORD`. Never commit `.env`.

The application creates the configured database and tables at startup. Prefer a dedicated MySQL account with only the permissions this demo needs instead of using the root account.

## Run

```powershell
python banking_system.py
```

Sign in with the local `BANK_ADMIN_PASSWORD` configured in `.env`.

## Database

The app creates two tables: `accounts` (account profile and balance) and `transactions` (deposit/withdrawal history). A reference schema is included in `database/schema.sql`.

## Tests

```powershell
pip install -r requirements-dev.txt
pytest -q
```

The unit tests cover validation and balance-calculation helpers. They do not require MySQL or launch the desktop GUI.

## Important limitations

This prototype is not a real banking platform. It does not provide customer identity management, customer authentication, password hashing for customers, MFA, KYC/AML compliance, authorization roles, immutable audit trails, reconciliation, payment-rail integration, encrypted backups, production-grade monitoring, or a reviewed threat model. The administrator environment password is only a local demo gate, not a substitute for a proper identity system.

Only use synthetic names, account numbers, emails, phone numbers, addresses, and transaction values.

## Legacy material excluded

The supplied archive contained two older console implementations with hardcoded database credentials and weak integer/plaintext password handling. They are intentionally excluded from this public repository. Generated PyInstaller `build/` and `dist/` folders and the old executable are also excluded. The supplied PyInstaller spec referenced an icon absent from the archive, so it is not included as a working packaging configuration.

## License

No license is included. Add one only after deciding how others may use and redistribute this project.

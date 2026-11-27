# Security notes

This is an educational desktop prototype, not software for real banking, payments, customer records, or production funds.

## Implemented safeguards

- Database credentials and the local demo administrator password are read from `.env`.
- `.env` is ignored by Git; `.env.example` contains placeholders only.
- SQL values use parameterized queries.
- Monetary calculations use `Decimal`.
- Transaction updates use a row lock and explicit commit/rollback.
- Input validation rejects non-finite and non-positive transaction amounts.
- Database identifiers are restricted before interpolation into DDL.
- The old console programs containing hardcoded credentials are excluded.

## Remaining risks and missing controls

- The admin password is a shared local secret, not a user identity system.
- No customer login, roles, MFA, password reset, or account-level authorization exists.
- No KYC/AML workflow, fraud detection, immutable ledger, reconciliation, or formal audit trail exists.
- No TLS configuration, secrets manager, encrypted backup process, monitoring, or incident response process is included.
- The GUI can display personal data; use synthetic records only.
- Error messages may contain database driver details and should be reviewed before wider distribution.
- The app has not undergone penetration testing or a formal threat model.

Never publish credentials, customer data, account details, or screenshots containing personal information. Rotate any secret that was ever committed publicly; deleting a file in a later commit does not remove it from Git history.

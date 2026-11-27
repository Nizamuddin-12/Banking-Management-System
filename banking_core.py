"""Small, side-effect-free validation helpers for the SecureBank demo."""
from decimal import Decimal, InvalidOperation
import hmac
import re


def parse_money(value: str | int | float | Decimal, *, allow_zero: bool = False) -> Decimal:
    """Parse a monetary amount into Decimal and reject invalid/non-finite values."""
    try:
        amount = Decimal(str(value).strip())
    except (InvalidOperation, ValueError, AttributeError):
        raise ValueError("Enter a valid monetary amount.") from None

    if not amount.is_finite():
        raise ValueError("Amount must be a finite number.")
    if amount < 0 or (amount == 0 and not allow_zero):
        raise ValueError("Amount must be greater than zero." if not allow_zero else "Amount cannot be negative.")
    return amount.quantize(Decimal("0.01"))


def validate_database_name(name: str) -> str:
    """Restrict a SQL database identifier before it is interpolated into DDL."""
    if not re.fullmatch(r"[A-Za-z0-9_]{1,64}", name or ""):
        raise ValueError("DB_NAME may contain only letters, digits, and underscores (max 64 characters).")
    return name


def verify_admin_password(entered: str, configured: str | None) -> bool:
    """Compare an entered password with a configured local demo password."""
    if not configured:
        return False
    return hmac.compare_digest(str(entered), configured)


def calculate_balance(current: str | Decimal, amount: str | Decimal, transaction_type: str) -> Decimal:
    """Return the new balance for a validated deposit or withdrawal."""
    current_balance = parse_money(current, allow_zero=True)
    transaction_amount = parse_money(amount)
    if transaction_type == "Deposit":
        return (current_balance + transaction_amount).quantize(Decimal("0.01"))
    if transaction_type == "Withdrawal":
        if current_balance < transaction_amount:
            raise ValueError("Insufficient balance.")
        return (current_balance - transaction_amount).quantize(Decimal("0.01"))
    raise ValueError("Transaction type must be Deposit or Withdrawal.")

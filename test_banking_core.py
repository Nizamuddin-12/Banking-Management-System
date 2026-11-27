from decimal import Decimal
import pytest

from banking_core import (
    calculate_balance,
    parse_money,
    validate_database_name,
    verify_admin_password,
)


@pytest.mark.parametrize(
    ("value", "expected"),
    [("12", Decimal("12.00")), ("12.3", Decimal("12.30")), ("0", Decimal("0.00"))],
)
def test_parse_money(value, expected):
    assert parse_money(value, allow_zero=True) == expected


@pytest.mark.parametrize("value", ["-1", "nan", "inf", "not-money"])
def test_parse_money_rejects_invalid_values(value):
    with pytest.raises(ValueError):
        parse_money(value)


def test_transaction_amount_must_be_positive():
    with pytest.raises(ValueError):
        parse_money("0")


def test_database_name_is_restricted():
    assert validate_database_name("banking_system") == "banking_system"
    with pytest.raises(ValueError):
        validate_database_name("banking_system; DROP DATABASE x")


def test_admin_password_comparison():
    assert verify_admin_password("local-secret", "local-secret")
    assert not verify_admin_password("wrong", "local-secret")
    assert not verify_admin_password("anything", None)


def test_deposit_calculation():
    assert calculate_balance("100.00", "25.50", "Deposit") == Decimal("125.50")


def test_withdrawal_calculation():
    assert calculate_balance("100.00", "25.50", "Withdrawal") == Decimal("74.50")


def test_insufficient_funds_rejected():
    with pytest.raises(ValueError, match="Insufficient balance"):
        calculate_balance("10.00", "25.00", "Withdrawal")


def test_invalid_transaction_type_rejected():
    with pytest.raises(ValueError):
        calculate_balance("10.00", "1.00", "Transfer")

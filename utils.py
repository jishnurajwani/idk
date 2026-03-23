"""Shared utility helpers for validation, hashing, and formatting."""

from __future__ import annotations

import hashlib
import hmac
import os
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import Iterable

from config import DATE_FORMAT


def hash_password(password: str, salt: str | None = None) -> str:
    """Hash a password using PBKDF2-HMAC-SHA256 with a per-user salt."""
    if salt is None:
        salt = os.urandom(16).hex()
    derived = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        200_000,
    ).hex()
    return f"{salt}${derived}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a plain password against a stored hash."""
    try:
        salt, expected = stored_hash.split("$", maxsplit=1)
    except ValueError:
        return False
    candidate = hash_password(password, salt).split("$", maxsplit=1)[1]
    return hmac.compare_digest(candidate, expected)


def parse_date(date_text: str):
    """Parse a yyyy-mm-dd string to a date object."""
    return datetime.strptime(date_text, DATE_FORMAT).date()


def validate_required(fields: dict[str, object]) -> list[str]:
    """Return validation messages for empty required fields."""
    errors: list[str] = []
    for label, value in fields.items():
        if value is None or str(value).strip() == "":
            errors.append(f"{label} is required.")
    return errors


def validate_non_negative_number(value: str, field_name: str) -> list[str]:
    errors: list[str] = []
    try:
        number = Decimal(str(value))
    except Exception:
        return [f"{field_name} must be a valid number."]
    if number < 0:
        errors.append(f"{field_name} cannot be negative.")
    return errors


def validate_integer(value: str, field_name: str, minimum: int = 0) -> list[str]:
    errors: list[str] = []
    try:
        number = int(value)
    except Exception:
        return [f"{field_name} must be a whole number."]
    if number < minimum:
        errors.append(f"{field_name} must be at least {minimum}.")
    return errors


def format_currency(amount: Decimal | float | int) -> str:
    value = Decimal(str(amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"${value:,.2f}"


def join_errors(errors: Iterable[str]) -> str:
    return "\n".join(error for error in errors if error)

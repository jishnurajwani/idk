"""Core business rules that are easy to test separately from the GUI."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, ROUND_HALF_UP


@dataclass(slots=True)
class BillBreakdown:
    nights: int
    room_charge: Decimal
    services_total: Decimal
    subtotal: Decimal
    tax_amount: Decimal
    total_amount: Decimal


def dates_overlap(start_a: date, end_a: date, start_b: date, end_b: date) -> bool:
    """Return True when two [check_in, check_out) ranges overlap."""
    return start_a < end_b and start_b < end_a


def validate_stay_dates(check_in: date, check_out: date) -> list[str]:
    errors: list[str] = []
    if check_out <= check_in:
        errors.append("Check-out date must be after check-in date.")
    return errors


def calculate_bill(room_rate: Decimal | float | int, nights: int, services_total: Decimal | float | int, tax_rate: Decimal | float | int) -> BillBreakdown:
    if nights <= 0:
        raise ValueError("Nights must be greater than zero.")

    quant = Decimal("0.01")
    room_rate_dec = Decimal(str(room_rate))
    services_dec = Decimal(str(services_total))
    tax_rate_dec = Decimal(str(tax_rate))

    room_charge = (room_rate_dec * nights).quantize(quant, rounding=ROUND_HALF_UP)
    subtotal = (room_charge + services_dec).quantize(quant, rounding=ROUND_HALF_UP)
    tax_amount = (subtotal * tax_rate_dec).quantize(quant, rounding=ROUND_HALF_UP)
    total = (subtotal + tax_amount).quantize(quant, rounding=ROUND_HALF_UP)

    return BillBreakdown(
        nights=nights,
        room_charge=room_charge,
        services_total=services_dec.quantize(quant, rounding=ROUND_HALF_UP),
        subtotal=subtotal,
        tax_amount=tax_amount,
        total_amount=total,
    )

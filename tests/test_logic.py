from __future__ import annotations

import unittest
from datetime import date
from decimal import Decimal

from logic import calculate_bill, dates_overlap, validate_stay_dates
from utils import hash_password, validate_integer, validate_non_negative_number, verify_password


class BookingLogicTests(unittest.TestCase):
    def test_overlap_detection_identifies_conflict(self):
        self.assertTrue(dates_overlap(date(2026, 5, 1), date(2026, 5, 5), date(2026, 5, 4), date(2026, 5, 10)))

    def test_overlap_detection_rejects_adjacent_bookings(self):
        self.assertFalse(dates_overlap(date(2026, 5, 1), date(2026, 5, 5), date(2026, 5, 5), date(2026, 5, 7)))

    def test_validate_stay_dates(self):
        self.assertEqual(validate_stay_dates(date(2026, 1, 1), date(2026, 1, 1)), ["Check-out date must be after check-in date."])


class BillingTests(unittest.TestCase):
    def test_calculate_bill(self):
        bill = calculate_bill(Decimal("120.00"), 3, Decimal("40.00"), Decimal("0.10"))
        self.assertEqual(bill.nights, 3)
        self.assertEqual(bill.room_charge, Decimal("360.00"))
        self.assertEqual(bill.subtotal, Decimal("400.00"))
        self.assertEqual(bill.tax_amount, Decimal("40.00"))
        self.assertEqual(bill.total_amount, Decimal("440.00"))


class ValidationAndAuthTests(unittest.TestCase):
    def test_password_hash_and_verify(self):
        stored = hash_password("secret123")
        self.assertTrue(verify_password("secret123", stored))
        self.assertFalse(verify_password("wrong", stored))

    def test_numeric_validation_helpers(self):
        self.assertEqual(validate_integer("3", "Adults", minimum=1), [])
        self.assertTrue(validate_integer("0", "Adults", minimum=1))
        self.assertEqual(validate_non_negative_number("5.75", "Rate"), [])
        self.assertTrue(validate_non_negative_number("-1", "Rate"))


if __name__ == "__main__":
    unittest.main()

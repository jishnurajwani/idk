"""Lightweight dataclasses representing app entities."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal


@dataclass(slots=True)
class User:
    user_id: int
    username: str
    role: str
    full_name: str


@dataclass(slots=True)
class Guest:
    guest_id: int
    full_name: str
    phone: str
    email: str
    address: str
    created_at: datetime


@dataclass(slots=True)
class Room:
    room_id: int
    room_number: str
    room_type: str
    capacity: int
    rate: Decimal
    status: str


@dataclass(slots=True)
class Reservation:
    reservation_id: int
    guest_id: int
    room_id: int
    check_in: date
    check_out: date
    adults: int
    children: int
    status: str


@dataclass(slots=True)
class Invoice:
    invoice_id: int
    reservation_id: int
    subtotal: Decimal
    services_total: Decimal
    tax_amount: Decimal
    total_amount: Decimal
    created_at: datetime

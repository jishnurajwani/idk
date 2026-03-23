"""Database connectivity and query helpers for the Hotel Management System."""

from __future__ import annotations

from contextlib import contextmanager
from decimal import Decimal
from pathlib import Path
from typing import Any, Iterable

import mysql.connector
from mysql.connector import Error

from config import DB_CONFIG, DEFAULT_ADMIN
from logic import calculate_bill
from utils import hash_password


class DatabaseManager:
    def __init__(self, config: dict[str, Any] | None = None) -> None:
        self.config = config or DB_CONFIG
        self.schema_path = Path(__file__).with_name("schema.sql")

    @contextmanager
    def connection(self):
        conn = None
        try:
            conn = mysql.connector.connect(**self.config)
            yield conn
        finally:
            if conn is not None and conn.is_connected():
                conn.close()

    def initialize_database(self) -> None:
        schema_sql = self.schema_path.read_text(encoding="utf-8")
        with self.connection() as conn:
            cursor = conn.cursor()
            for statement in [item.strip() for item in schema_sql.split(";") if item.strip()]:
                cursor.execute(statement)
            conn.commit()
        self._seed_default_admin()

    def _seed_default_admin(self) -> None:
        existing = self.fetchone("SELECT user_id FROM users WHERE username = %s", (DEFAULT_ADMIN["username"],))
        if existing:
            return
        self.execute(
            """
            INSERT INTO users (username, password_hash, role, full_name)
            VALUES (%s, %s, %s, %s)
            """,
            (
                DEFAULT_ADMIN["username"],
                hash_password(DEFAULT_ADMIN["password"]),
                DEFAULT_ADMIN["role"],
                DEFAULT_ADMIN["full_name"],
            ),
        )

    def execute(self, query: str, params: Iterable[Any] | None = None, *, commit: bool = True) -> int:
        with self.connection() as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(query, params or ())
            if commit:
                conn.commit()
            return cursor.lastrowid

    def executemany(self, query: str, seq_of_params: list[tuple[Any, ...]]) -> None:
        with self.connection() as conn:
            cursor = conn.cursor()
            cursor.executemany(query, seq_of_params)
            conn.commit()

    def fetchall(self, query: str, params: Iterable[Any] | None = None) -> list[dict[str, Any]]:
        with self.connection() as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(query, params or ())
            return list(cursor.fetchall())

    def fetchone(self, query: str, params: Iterable[Any] | None = None) -> dict[str, Any] | None:
        with self.connection() as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(query, params or ())
            return cursor.fetchone()

    def ping(self) -> None:
        with self.connection() as conn:
            conn.ping(reconnect=True, attempts=1, delay=0)

    # User operations
    def get_user_by_username(self, username: str) -> dict[str, Any] | None:
        return self.fetchone("SELECT * FROM users WHERE username = %s", (username,))

    # Guest operations
    def add_guest(self, full_name: str, phone: str, email: str, address: str) -> int:
        return self.execute(
            "INSERT INTO guests (full_name, phone, email, address) VALUES (%s, %s, %s, %s)",
            (full_name, phone, email, address),
        )

    def update_guest(self, guest_id: int, full_name: str, phone: str, email: str, address: str) -> None:
        self.execute(
            "UPDATE guests SET full_name = %s, phone = %s, email = %s, address = %s WHERE guest_id = %s",
            (full_name, phone, email, address, guest_id),
        )

    def search_guests(self, keyword: str = "") -> list[dict[str, Any]]:
        like = f"%{keyword}%"
        return self.fetchall(
            """
            SELECT * FROM guests
            WHERE full_name LIKE %s OR phone LIKE %s OR email LIKE %s
            ORDER BY created_at DESC
            """,
            (like, like, like),
        )

    def get_all_guests(self) -> list[dict[str, Any]]:
        return self.fetchall("SELECT * FROM guests ORDER BY full_name")

    # Room operations
    def add_room(self, room_number: str, room_type: str, capacity: int, rate: Decimal, status: str, description: str) -> int:
        return self.execute(
            """
            INSERT INTO rooms (room_number, room_type, capacity, rate, status, description)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (room_number, room_type, capacity, rate, status, description),
        )

    def update_room(self, room_id: int, room_number: str, room_type: str, capacity: int, rate: Decimal, status: str, description: str) -> None:
        self.execute(
            """
            UPDATE rooms
            SET room_number = %s, room_type = %s, capacity = %s, rate = %s, status = %s, description = %s
            WHERE room_id = %s
            """,
            (room_number, room_type, capacity, rate, status, description, room_id),
        )

    def search_rooms(self, keyword: str = "") -> list[dict[str, Any]]:
        like = f"%{keyword}%"
        return self.fetchall(
            """
            SELECT * FROM rooms
            WHERE room_number LIKE %s OR room_type LIKE %s OR status LIKE %s
            ORDER BY room_number
            """,
            (like, like, like),
        )

    def get_available_rooms(self) -> list[dict[str, Any]]:
        return self.fetchall("SELECT * FROM rooms WHERE status = 'available' ORDER BY room_number")

    # Reservation operations
    def reservation_conflicts(self, room_id: int, check_in: str, check_out: str, exclude_reservation_id: int | None = None) -> list[dict[str, Any]]:
        query = """
            SELECT reservation_id, check_in, check_out, status
            FROM reservations
            WHERE room_id = %s
              AND status IN ('booked', 'checked_in')
              AND check_in < %s
              AND check_out > %s
        """
        params: list[Any] = [room_id, check_out, check_in]
        if exclude_reservation_id is not None:
            query += " AND reservation_id <> %s"
            params.append(exclude_reservation_id)
        return self.fetchall(query, tuple(params))

    def add_reservation(
        self,
        guest_id: int,
        room_id: int,
        check_in: str,
        check_out: str,
        adults: int,
        children: int,
        notes: str,
    ) -> int:
        return self.execute(
            """
            INSERT INTO reservations (guest_id, room_id, check_in, check_out, adults, children, notes)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (guest_id, room_id, check_in, check_out, adults, children, notes),
        )

    def update_reservation(
        self,
        reservation_id: int,
        guest_id: int,
        room_id: int,
        check_in: str,
        check_out: str,
        adults: int,
        children: int,
        status: str,
        notes: str,
    ) -> None:
        self.execute(
            """
            UPDATE reservations
            SET guest_id = %s, room_id = %s, check_in = %s, check_out = %s,
                adults = %s, children = %s, status = %s, notes = %s
            WHERE reservation_id = %s
            """,
            (guest_id, room_id, check_in, check_out, adults, children, status, notes, reservation_id),
        )

    def cancel_reservation(self, reservation_id: int) -> None:
        self.execute("UPDATE reservations SET status = 'cancelled' WHERE reservation_id = %s", (reservation_id,))

    def get_reservations(self, keyword: str = "") -> list[dict[str, Any]]:
        like = f"%{keyword}%"
        return self.fetchall(
            """
            SELECT r.*, g.full_name AS guest_name, rm.room_number, rm.rate
            FROM reservations r
            JOIN guests g ON g.guest_id = r.guest_id
            JOIN rooms rm ON rm.room_id = r.room_id
            WHERE CAST(r.reservation_id AS CHAR) LIKE %s
               OR g.full_name LIKE %s
               OR rm.room_number LIKE %s
               OR r.status LIKE %s
            ORDER BY r.check_in DESC
            """,
            (like, like, like, like),
        )

    def get_reservation(self, reservation_id: int) -> dict[str, Any] | None:
        return self.fetchone(
            """
            SELECT r.*, g.full_name AS guest_name, rm.room_number, rm.rate, rm.room_type
            FROM reservations r
            JOIN guests g ON g.guest_id = r.guest_id
            JOIN rooms rm ON rm.room_id = r.room_id
            WHERE r.reservation_id = %s
            """,
            (reservation_id,),
        )

    def get_room_availability(self, check_in: str, check_out: str) -> list[dict[str, Any]]:
        return self.fetchall(
            """
            SELECT rm.*
            FROM rooms rm
            WHERE rm.status = 'available'
              AND NOT EXISTS (
                    SELECT 1
                    FROM reservations r
                    WHERE r.room_id = rm.room_id
                      AND r.status IN ('booked', 'checked_in')
                      AND r.check_in < %s
                      AND r.check_out > %s
              )
            ORDER BY rm.room_number
            """,
            (check_out, check_in),
        )

    # Service and invoice operations
    def add_service(self, reservation_id: int, service_name: str, cost: Decimal) -> int:
        return self.execute(
            "INSERT INTO services (reservation_id, service_name, cost) VALUES (%s, %s, %s)",
            (reservation_id, service_name, cost),
        )

    def get_services_for_reservation(self, reservation_id: int) -> list[dict[str, Any]]:
        return self.fetchall(
            "SELECT * FROM services WHERE reservation_id = %s ORDER BY created_at DESC",
            (reservation_id,),
        )

    def calculate_invoice_preview(self, reservation_id: int, tax_rate: Decimal) -> dict[str, Any]:
        reservation = self.get_reservation(reservation_id)
        if reservation is None:
            raise ValueError("Reservation not found.")
        services = self.get_services_for_reservation(reservation_id)
        nights = (reservation["check_out"] - reservation["check_in"]).days
        services_total = sum(Decimal(str(item["cost"])) for item in services)
        breakdown = calculate_bill(reservation["rate"], nights, services_total, tax_rate)
        return {
            "reservation": reservation,
            "services": services,
            "breakdown": breakdown,
        }

    def generate_invoice(self, reservation_id: int, tax_rate: Decimal, generated_by: int | None) -> int:
        preview = self.calculate_invoice_preview(reservation_id, tax_rate)
        breakdown = preview["breakdown"]
        return self.execute(
            """
            INSERT INTO invoices (reservation_id, subtotal, services_total, tax_amount, total_amount, generated_by)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (
                reservation_id,
                breakdown.subtotal,
                breakdown.services_total,
                breakdown.tax_amount,
                breakdown.total_amount,
                generated_by,
            ),
        )

    def get_invoices(self) -> list[dict[str, Any]]:
        return self.fetchall(
            """
            SELECT i.*, r.check_in, r.check_out, g.full_name AS guest_name, rm.room_number
            FROM invoices i
            JOIN reservations r ON r.reservation_id = i.reservation_id
            JOIN guests g ON g.guest_id = r.guest_id
            JOIN rooms rm ON rm.room_id = r.room_id
            ORDER BY i.created_at DESC
            """
        )

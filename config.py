"""Application configuration for the Hotel Management System."""

from __future__ import annotations

import os

APP_NAME = "Hotel Management System"
DEFAULT_TAX_RATE = 0.10
DATE_FORMAT = "%Y-%m-%d"

DB_CONFIG = {
    "host": os.getenv("HOTEL_DB_HOST", "localhost"),
    "user": os.getenv("HOTEL_DB_USER", "root"),
    "password": os.getenv("HOTEL_DB_PASSWORD", "password"),
    "database": os.getenv("HOTEL_DB_NAME", "hotel_management"),
    "port": int(os.getenv("HOTEL_DB_PORT", "3306")),
}

DEFAULT_ADMIN = {
    "username": os.getenv("HOTEL_ADMIN_USER", "admin"),
    "password": os.getenv("HOTEL_ADMIN_PASSWORD", "admin123"),
    "role": "manager",
    "full_name": "System Administrator",
}

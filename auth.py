"""Authentication helpers used by the login GUI."""

from __future__ import annotations

from db import DatabaseManager
from utils import verify_password


class AuthManager:
    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    def authenticate(self, username: str, password: str):
        user = self.db.get_user_by_username(username)
        if not user:
            return None
        if not verify_password(password, user["password_hash"]):
            return None
        return user

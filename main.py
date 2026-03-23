"""Tkinter desktop entry point for the Hotel Management System."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox

from auth import AuthManager
from config import APP_NAME
from db import DatabaseManager
from ui_billing import BillingFrame
from ui_dashboard import DashboardHomeFrame
from ui_guests import GuestsFrame
from ui_login import LoginFrame
from ui_reservations import ReservationsFrame
from ui_rooms import RoomsFrame
from ui_search import SearchFrame


class HotelManagementApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(APP_NAME)
        self.geometry("1280x760")
        self.minsize(1100, 680)
        self.style = ttk.Style(self)
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass

        self.db = DatabaseManager()
        self.auth = AuthManager(self.db)
        self.current_user = None

        self.container = ttk.Frame(self, padding=12)
        self.container.pack(fill="both", expand=True)
        self.show_login()

    def show_login(self) -> None:
        self._clear_container()
        login = LoginFrame(self.container, self.handle_login)
        login.pack(fill="both", expand=True)

    def handle_login(self, username: str, password: str) -> None:
        try:
            self.db.initialize_database()
            user = self.auth.authenticate(username, password)
        except Exception as exc:
            messagebox.showerror(
                "Database Error",
                f"Could not connect to MySQL. Check config.py and ensure the hotel_management database exists.\n\nDetails: {exc}",
            )
            return
        if user is None:
            messagebox.showerror("Login Failed", "Invalid username or password.")
            return
        self.current_user = user
        self.show_dashboard()

    def show_dashboard(self) -> None:
        self._clear_container()

        top_bar = ttk.Frame(self.container)
        top_bar.pack(fill="x", pady=(0, 12))
        ttk.Label(top_bar, text=APP_NAME, font=("Segoe UI", 18, "bold")).pack(side="left")
        ttk.Label(top_bar, text=f"Logged in as: {self.current_user['full_name']} ({self.current_user['role']})").pack(side="right")

        notebook = ttk.Notebook(self.container)
        notebook.pack(fill="both", expand=True)

        dashboard_tab = DashboardHomeFrame(notebook, self.current_user, self.logout)
        guests_tab = GuestsFrame(notebook, self.db)
        rooms_tab = RoomsFrame(notebook, self.db)
        reservations_tab = ReservationsFrame(notebook, self.db)
        billing_tab = BillingFrame(notebook, self.db, self.get_current_user)
        search_tab = SearchFrame(notebook, self.db)

        notebook.add(dashboard_tab, text="Dashboard")
        notebook.add(guests_tab, text="Guests")
        notebook.add(rooms_tab, text="Rooms")
        notebook.add(reservations_tab, text="Reservations")
        notebook.add(billing_tab, text="Billing")
        notebook.add(search_tab, text="Search")

    def logout(self) -> None:
        self.current_user = None
        self.show_login()

    def get_current_user(self):
        return self.current_user

    def _clear_container(self) -> None:
        for widget in self.container.winfo_children():
            widget.destroy()


def main() -> None:
    app = HotelManagementApp()
    app.mainloop()


if __name__ == "__main__":
    main()

"""Dashboard tab shown after successful login."""

from __future__ import annotations

from tkinter import ttk


class DashboardHomeFrame(ttk.Frame):
    def __init__(self, master, user, on_logout) -> None:
        super().__init__(master, padding=18)
        self.user = user
        self.on_logout = on_logout
        self.columnconfigure(0, weight=1)

        ttk.Label(self, text="Dashboard", font=("Segoe UI", 18, "bold")).grid(row=0, column=0, sticky="w")
        ttk.Label(
            self,
            text=f"Welcome, {user['full_name']} ({user['role']}). Use the tabs above to manage the hotel.",
        ).grid(row=1, column=0, sticky="w", pady=(8, 16))

        summary = ttk.LabelFrame(self, text="Core Features", padding=12)
        summary.grid(row=2, column=0, sticky="nsew")
        summary.columnconfigure(0, weight=1)

        features = [
            "Staff authentication with hashed passwords.",
            "Guest, room, reservation, service, and invoice records stored in MySQL.",
            "Booking conflict detection prevents overlapping reservations for the same room.",
            "Billing calculates nights, room charge, services, tax, and total invoice amount.",
            "Search tools help staff find guests, rooms, reservations, and available rooms quickly.",
        ]
        for index, feature in enumerate(features, start=0):
            ttk.Label(summary, text=f"• {feature}").grid(row=index, column=0, sticky="w", pady=2)

        ttk.Button(self, text="Logout", command=self.on_logout).grid(row=3, column=0, sticky="e", pady=(16, 0))

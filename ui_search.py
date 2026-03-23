"""General search and availability page."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox

from utils import join_errors, parse_date, validate_required


class SearchFrame(ttk.Frame):
    def __init__(self, master, db) -> None:
        super().__init__(master, padding=12)
        self.db = db

        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=1)

        self.keyword_var = tk.StringVar()
        self.check_in_var = tk.StringVar()
        self.check_out_var = tk.StringVar()

        self._build_search_area()
        self._build_results_area()

    def _build_search_area(self) -> None:
        left = ttk.LabelFrame(self, text="Search Stored Records", padding=12)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 12), pady=(0, 12))
        left.columnconfigure(1, weight=1)

        ttk.Label(left, text="Keyword").grid(row=0, column=0, sticky="w", pady=4)
        ttk.Entry(left, textvariable=self.keyword_var).grid(row=0, column=1, sticky="ew", pady=4)
        ttk.Button(left, text="Search", command=self.run_search).grid(row=0, column=2, padx=(8, 0))

        self.summary = tk.Text(left, width=60, height=18, state="disabled")
        self.summary.grid(row=1, column=0, columnspan=3, sticky="nsew", pady=(12, 0))
        left.rowconfigure(1, weight=1)

        right = ttk.LabelFrame(self, text="Check Room Availability", padding=12)
        right.grid(row=0, column=1, sticky="nsew", pady=(0, 12))
        right.columnconfigure(1, weight=1)

        ttk.Label(right, text="Check-in").grid(row=0, column=0, sticky="w", pady=4)
        ttk.Entry(right, textvariable=self.check_in_var).grid(row=0, column=1, sticky="ew", pady=4)
        ttk.Label(right, text="Check-out").grid(row=1, column=0, sticky="w", pady=4)
        ttk.Entry(right, textvariable=self.check_out_var).grid(row=1, column=1, sticky="ew", pady=4)
        ttk.Button(right, text="Check Availability", command=self.run_availability).grid(row=2, column=0, columnspan=2, sticky="ew", pady=(8, 0))

        self.available_list = tk.Listbox(right, height=14)
        self.available_list.grid(row=3, column=0, columnspan=2, sticky="nsew", pady=(12, 0))
        right.rowconfigure(3, weight=1)

    def _build_results_area(self) -> None:
        bottom = ttk.LabelFrame(self, text="Reservations Overview", padding=12)
        bottom.grid(row=1, column=0, columnspan=2, sticky="nsew")
        bottom.columnconfigure(0, weight=1)
        bottom.rowconfigure(0, weight=1)

        columns = ("reservation_id", "guest_name", "room_number", "check_in", "check_out", "status")
        self.tree = ttk.Treeview(bottom, columns=columns, show="headings", height=12)
        for col, width in {"reservation_id": 90, "guest_name": 170, "room_number": 90, "check_in": 90, "check_out": 90, "status": 100}.items():
            self.tree.heading(col, text=col.replace("_", " ").title())
            self.tree.column(col, width=width, anchor="w")
        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(bottom, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.run_search()

    def run_search(self) -> None:
        keyword = self.keyword_var.get().strip()
        guests = self.db.search_guests(keyword)
        rooms = self.db.search_rooms(keyword)
        reservations = self.db.get_reservations(keyword)

        lines = [
            f"Guests found: {len(guests)}",
            *(f"  - {guest['guest_id']}: {guest['full_name']} ({guest['phone']})" for guest in guests[:10]),
            "",
            f"Rooms found: {len(rooms)}",
            *(f"  - Room {room['room_number']} / {room['room_type']} / {room['status']}" for room in rooms[:10]),
            "",
            f"Reservations found: {len(reservations)}",
            *(f"  - #{reservation['reservation_id']} {reservation['guest_name']} / Room {reservation['room_number']} / {reservation['status']}" for reservation in reservations[:10]),
        ]
        self.summary.configure(state="normal")
        self.summary.delete("1.0", "end")
        self.summary.insert("1.0", "\n".join(lines))
        self.summary.configure(state="disabled")

        for item in self.tree.get_children():
            self.tree.delete(item)
        for reservation in reservations:
            self.tree.insert(
                "",
                "end",
                values=(reservation["reservation_id"], reservation["guest_name"], reservation["room_number"], reservation["check_in"], reservation["check_out"], reservation["status"]),
            )

    def run_availability(self) -> None:
        errors = validate_required({"Check-in": self.check_in_var.get(), "Check-out": self.check_out_var.get()})
        if errors:
            messagebox.showerror("Validation Error", join_errors(errors))
            return
        try:
            check_in = parse_date(self.check_in_var.get())
            check_out = parse_date(self.check_out_var.get())
        except ValueError:
            messagebox.showerror("Validation Error", "Dates must use YYYY-MM-DD format.")
            return
        if check_out <= check_in:
            messagebox.showerror("Validation Error", "Check-out date must be after check-in date.")
            return
        available = self.db.get_room_availability(self.check_in_var.get(), self.check_out_var.get())
        self.available_list.delete(0, "end")
        if not available:
            self.available_list.insert("end", "No rooms available for that date range.")
            return
        for room in available:
            self.available_list.insert("end", f"Room {room['room_number']} - {room['room_type']} - ${room['rate']}/night")

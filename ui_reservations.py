"""Reservation management interface with conflict detection and availability checks."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox

from utils import join_errors, parse_date, validate_integer, validate_required


class ReservationsFrame(ttk.Frame):
    def __init__(self, master, db) -> None:
        super().__init__(master, padding=12)
        self.db = db
        self.selected_reservation_id: int | None = None
        self.guest_map: dict[str, int] = {}
        self.room_map: dict[str, int] = {}

        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=2)
        self.rowconfigure(1, weight=1)

        self._build_form()
        self._build_table()
        self.refresh_dropdowns()
        self.refresh_reservations()

    def _build_form(self) -> None:
        form = ttk.LabelFrame(self, text="Reservation Details", padding=12)
        form.grid(row=0, column=0, sticky="nsew", padx=(0, 12), pady=(0, 12))
        form.columnconfigure(1, weight=1)

        self.vars = {
            "guest": tk.StringVar(),
            "room": tk.StringVar(),
            "check_in": tk.StringVar(),
            "check_out": tk.StringVar(),
            "adults": tk.StringVar(value="1"),
            "children": tk.StringVar(value="0"),
            "status": tk.StringVar(value="booked"),
            "notes": tk.StringVar(),
        }

        fields = [
            ("Guest", "guest"),
            ("Room", "room"),
            ("Check-in (YYYY-MM-DD)", "check_in"),
            ("Check-out (YYYY-MM-DD)", "check_out"),
            ("Adults", "adults"),
            ("Children", "children"),
        ]
        for row, (label, key) in enumerate(fields):
            ttk.Label(form, text=label).grid(row=row, column=0, sticky="w", pady=4)
            if key == "guest":
                self.guest_combo = ttk.Combobox(form, textvariable=self.vars[key], state="readonly")
                self.guest_combo.grid(row=row, column=1, sticky="ew", pady=4)
            elif key == "room":
                self.room_combo = ttk.Combobox(form, textvariable=self.vars[key], state="readonly")
                self.room_combo.grid(row=row, column=1, sticky="ew", pady=4)
            else:
                ttk.Entry(form, textvariable=self.vars[key]).grid(row=row, column=1, sticky="ew", pady=4)

        ttk.Label(form, text="Status").grid(row=6, column=0, sticky="w", pady=4)
        ttk.Combobox(form, textvariable=self.vars["status"], values=["booked", "checked_in", "completed", "cancelled"], state="readonly").grid(row=6, column=1, sticky="ew", pady=4)
        ttk.Label(form, text="Notes").grid(row=7, column=0, sticky="w", pady=4)
        ttk.Entry(form, textvariable=self.vars["notes"]).grid(row=7, column=1, sticky="ew", pady=4)

        button_row = ttk.Frame(form)
        button_row.grid(row=8, column=0, columnspan=2, sticky="ew", pady=(12, 0))
        ttk.Button(button_row, text="Create Reservation", command=self.create_reservation).pack(side="left")
        ttk.Button(button_row, text="Update Reservation", command=self.update_reservation).pack(side="left", padx=8)
        ttk.Button(button_row, text="Cancel Reservation", command=self.cancel_reservation).pack(side="left")
        ttk.Button(button_row, text="Check Availability", command=self.check_availability_popup).pack(side="left", padx=8)
        ttk.Button(button_row, text="Clear", command=self.clear_form).pack(side="left")

    def _build_table(self) -> None:
        table_frame = ttk.LabelFrame(self, text="Reservation Records", padding=12)
        table_frame.grid(row=0, column=1, rowspan=2, sticky="nsew")
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(1, weight=1)

        search_row = ttk.Frame(table_frame)
        search_row.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        search_row.columnconfigure(1, weight=1)
        self.search_var = tk.StringVar()
        ttk.Label(search_row, text="Search").grid(row=0, column=0, padx=(0, 6))
        ttk.Entry(search_row, textvariable=self.search_var).grid(row=0, column=1, sticky="ew")
        ttk.Button(search_row, text="Find", command=self.refresh_reservations).grid(row=0, column=2, padx=(6, 0))

        columns = ("reservation_id", "guest_name", "room_number", "check_in", "check_out", "status")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=16)
        widths = {"reservation_id": 90, "guest_name": 160, "room_number": 95, "check_in": 95, "check_out": 95, "status": 110}
        for col in columns:
            self.tree.heading(col, text=col.replace("_", " ").title())
            self.tree.column(col, width=widths[col], anchor="w")
        self.tree.grid(row=1, column=0, sticky="nsew")
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=1, column=1, sticky="ns")

    def refresh_dropdowns(self) -> None:
        guests = self.db.get_all_guests()
        rooms = self.db.search_rooms()
        self.guest_map = {f"{guest['guest_id']} - {guest['full_name']}": guest["guest_id"] for guest in guests}
        self.room_map = {f"{room['room_id']} - Room {room['room_number']} ({room['room_type']})": room["room_id"] for room in rooms}
        self.guest_combo["values"] = list(self.guest_map.keys())
        self.room_combo["values"] = list(self.room_map.keys())

    def refresh_reservations(self) -> None:
        self.refresh_dropdowns()
        for item in self.tree.get_children():
            self.tree.delete(item)
        for reservation in self.db.get_reservations(self.search_var.get().strip()):
            self.tree.insert(
                "",
                "end",
                values=(
                    reservation["reservation_id"],
                    reservation["guest_name"],
                    reservation["room_number"],
                    reservation["check_in"],
                    reservation["check_out"],
                    reservation["status"],
                ),
            )

    def on_tree_select(self, _event=None) -> None:
        selected = self.tree.selection()
        if not selected:
            return
        reservation_id = int(self.tree.item(selected[0], "values")[0])
        reservation = self.db.get_reservation(reservation_id)
        if reservation is None:
            return
        self.selected_reservation_id = reservation_id
        guest_label = next((label for label, guest_id in self.guest_map.items() if guest_id == reservation["guest_id"]), "")
        room_label = next((label for label, room_id in self.room_map.items() if room_id == reservation["room_id"]), "")
        self.vars["guest"].set(guest_label)
        self.vars["room"].set(room_label)
        self.vars["check_in"].set(str(reservation["check_in"]))
        self.vars["check_out"].set(str(reservation["check_out"]))
        self.vars["adults"].set(str(reservation["adults"]))
        self.vars["children"].set(str(reservation["children"]))
        self.vars["status"].set(reservation["status"])
        self.vars["notes"].set(reservation.get("notes") or "")

    def validate(self) -> tuple[list[str], int | None, int | None]:
        errors = validate_required(
            {
                "Guest": self.vars["guest"].get(),
                "Room": self.vars["room"].get(),
                "Check-in": self.vars["check_in"].get(),
                "Check-out": self.vars["check_out"].get(),
            }
        )
        errors.extend(validate_integer(self.vars["adults"].get(), "Adults", minimum=1))
        errors.extend(validate_integer(self.vars["children"].get(), "Children", minimum=0))
        guest_id = self.guest_map.get(self.vars["guest"].get())
        room_id = self.room_map.get(self.vars["room"].get())
        if guest_id is None:
            errors.append("Select a valid guest.")
        if room_id is None:
            errors.append("Select a valid room.")
        if errors:
            return errors, guest_id, room_id
        try:
            check_in = parse_date(self.vars["check_in"].get())
            check_out = parse_date(self.vars["check_out"].get())
        except ValueError:
            errors.append("Dates must use YYYY-MM-DD format.")
            return errors, guest_id, room_id
        if check_out <= check_in:
            errors.append("Check-out date must be after check-in date.")
        return errors, guest_id, room_id

    def _ensure_no_conflict(self, room_id: int) -> bool:
        conflicts = self.db.reservation_conflicts(
            room_id,
            self.vars["check_in"].get(),
            self.vars["check_out"].get(),
            exclude_reservation_id=self.selected_reservation_id,
        )
        if conflicts:
            conflict = conflicts[0]
            messagebox.showerror(
                "Room Unavailable",
                f"Room is unavailable because it already has reservation #{conflict['reservation_id']} from {conflict['check_in']} to {conflict['check_out']}.",
            )
            return False
        return True

    def create_reservation(self) -> None:
        errors, guest_id, room_id = self.validate()
        if errors:
            messagebox.showerror("Validation Error", join_errors(errors))
            return
        if not self._ensure_no_conflict(room_id):
            return
        self.db.add_reservation(
            guest_id,
            room_id,
            self.vars["check_in"].get(),
            self.vars["check_out"].get(),
            int(self.vars["adults"].get()),
            int(self.vars["children"].get()),
            self.vars["notes"].get().strip(),
        )
        messagebox.showinfo("Success", "Reservation created successfully.")
        self.clear_form()
        self.refresh_reservations()

    def update_reservation(self) -> None:
        if self.selected_reservation_id is None:
            messagebox.showerror("No Selection", "Select a reservation first.")
            return
        errors, guest_id, room_id = self.validate()
        if errors:
            messagebox.showerror("Validation Error", join_errors(errors))
            return
        if self.vars["status"].get() in {"booked", "checked_in"} and not self._ensure_no_conflict(room_id):
            return
        self.db.update_reservation(
            self.selected_reservation_id,
            guest_id,
            room_id,
            self.vars["check_in"].get(),
            self.vars["check_out"].get(),
            int(self.vars["adults"].get()),
            int(self.vars["children"].get()),
            self.vars["status"].get(),
            self.vars["notes"].get().strip(),
        )
        messagebox.showinfo("Success", "Reservation updated successfully.")
        self.refresh_reservations()

    def cancel_reservation(self) -> None:
        if self.selected_reservation_id is None:
            messagebox.showerror("No Selection", "Select a reservation first.")
            return
        self.db.cancel_reservation(self.selected_reservation_id)
        messagebox.showinfo("Success", "Reservation cancelled successfully.")
        self.refresh_reservations()

    def check_availability_popup(self) -> None:
        errors = validate_required({"Check-in": self.vars["check_in"].get(), "Check-out": self.vars["check_out"].get()})
        if errors:
            messagebox.showerror("Validation Error", join_errors(errors))
            return
        try:
            check_in = parse_date(self.vars["check_in"].get())
            check_out = parse_date(self.vars["check_out"].get())
        except ValueError:
            messagebox.showerror("Validation Error", "Dates must use YYYY-MM-DD format.")
            return
        if check_out <= check_in:
            messagebox.showerror("Validation Error", "Check-out date must be after check-in date.")
            return
        available = self.db.get_room_availability(self.vars["check_in"].get(), self.vars["check_out"].get())
        if not available:
            messagebox.showinfo("Availability", "No rooms are available for that date range.")
            return
        lines = [f"Room {room['room_number']} - {room['room_type']} (${room['rate']}/night)" for room in available]
        messagebox.showinfo("Available Rooms", "\n".join(lines))

    def clear_form(self) -> None:
        self.selected_reservation_id = None
        self.vars["guest"].set("")
        self.vars["room"].set("")
        self.vars["check_in"].set("")
        self.vars["check_out"].set("")
        self.vars["adults"].set("1")
        self.vars["children"].set("0")
        self.vars["status"].set("booked")
        self.vars["notes"].set("")

"""Room management interface."""

from __future__ import annotations

import tkinter as tk
from decimal import Decimal
from tkinter import ttk, messagebox

from utils import join_errors, validate_integer, validate_non_negative_number, validate_required


class RoomsFrame(ttk.Frame):
    def __init__(self, master, db) -> None:
        super().__init__(master, padding=12)
        self.db = db
        self.selected_room_id: int | None = None

        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=2)
        self.rowconfigure(1, weight=1)

        self._build_form()
        self._build_table()
        self.refresh_rooms()

    def _build_form(self) -> None:
        form = ttk.LabelFrame(self, text="Room Details", padding=12)
        form.grid(row=0, column=0, sticky="nsew", padx=(0, 12), pady=(0, 12))
        form.columnconfigure(1, weight=1)

        self.vars = {
            "room_number": tk.StringVar(),
            "room_type": tk.StringVar(),
            "capacity": tk.StringVar(value="2"),
            "rate": tk.StringVar(value="100.00"),
            "status": tk.StringVar(value="available"),
            "description": tk.StringVar(),
        }

        ttk.Label(form, text="Room Number").grid(row=0, column=0, sticky="w", pady=4)
        ttk.Entry(form, textvariable=self.vars["room_number"]).grid(row=0, column=1, sticky="ew", pady=4)
        ttk.Label(form, text="Room Type").grid(row=1, column=0, sticky="w", pady=4)
        ttk.Entry(form, textvariable=self.vars["room_type"]).grid(row=1, column=1, sticky="ew", pady=4)
        ttk.Label(form, text="Capacity").grid(row=2, column=0, sticky="w", pady=4)
        ttk.Entry(form, textvariable=self.vars["capacity"]).grid(row=2, column=1, sticky="ew", pady=4)
        ttk.Label(form, text="Nightly Rate").grid(row=3, column=0, sticky="w", pady=4)
        ttk.Entry(form, textvariable=self.vars["rate"]).grid(row=3, column=1, sticky="ew", pady=4)
        ttk.Label(form, text="Status").grid(row=4, column=0, sticky="w", pady=4)
        ttk.Combobox(form, textvariable=self.vars["status"], values=["available", "maintenance", "inactive"], state="readonly").grid(row=4, column=1, sticky="ew", pady=4)
        ttk.Label(form, text="Description").grid(row=5, column=0, sticky="w", pady=4)
        ttk.Entry(form, textvariable=self.vars["description"]).grid(row=5, column=1, sticky="ew", pady=4)

        button_row = ttk.Frame(form)
        button_row.grid(row=6, column=0, columnspan=2, sticky="ew", pady=(12, 0))
        ttk.Button(button_row, text="Add Room", command=self.add_room).pack(side="left")
        ttk.Button(button_row, text="Update Room", command=self.update_room).pack(side="left", padx=8)
        ttk.Button(button_row, text="Clear", command=self.clear_form).pack(side="left")

    def _build_table(self) -> None:
        table_frame = ttk.LabelFrame(self, text="Room Records", padding=12)
        table_frame.grid(row=0, column=1, rowspan=2, sticky="nsew")
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(1, weight=1)

        search_row = ttk.Frame(table_frame)
        search_row.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        search_row.columnconfigure(1, weight=1)
        self.search_var = tk.StringVar()
        ttk.Label(search_row, text="Search").grid(row=0, column=0, padx=(0, 6))
        ttk.Entry(search_row, textvariable=self.search_var).grid(row=0, column=1, sticky="ew")
        ttk.Button(search_row, text="Find", command=self.refresh_rooms).grid(row=0, column=2, padx=(6, 0))

        columns = ("room_id", "room_number", "room_type", "capacity", "rate", "status")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=16)
        for col, width in {
            "room_id": 70,
            "room_number": 95,
            "room_type": 120,
            "capacity": 85,
            "rate": 100,
            "status": 110,
        }.items():
            self.tree.heading(col, text=col.replace("_", " ").title())
            self.tree.column(col, width=width, anchor="w")
        self.tree.grid(row=1, column=0, sticky="nsew")
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=1, column=1, sticky="ns")

    def refresh_rooms(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        for room in self.db.search_rooms(self.search_var.get().strip()):
            self.tree.insert(
                "",
                "end",
                values=(room["room_id"], room["room_number"], room["room_type"], room["capacity"], room["rate"], room["status"]),
            )

    def on_tree_select(self, _event=None) -> None:
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0], "values")
        self.selected_room_id = int(values[0])
        self.vars["room_number"].set(values[1])
        self.vars["room_type"].set(values[2])
        self.vars["capacity"].set(values[3])
        self.vars["rate"].set(values[4])
        self.vars["status"].set(values[5])

    def validate(self) -> list[str]:
        errors = validate_required(
            {
                "Room Number": self.vars["room_number"].get(),
                "Room Type": self.vars["room_type"].get(),
                "Capacity": self.vars["capacity"].get(),
                "Nightly Rate": self.vars["rate"].get(),
            }
        )
        errors.extend(validate_integer(self.vars["capacity"].get(), "Capacity", minimum=1))
        errors.extend(validate_non_negative_number(self.vars["rate"].get(), "Nightly Rate"))
        return errors

    def add_room(self) -> None:
        errors = self.validate()
        if errors:
            messagebox.showerror("Validation Error", join_errors(errors))
            return
        self.db.add_room(
            self.vars["room_number"].get().strip(),
            self.vars["room_type"].get().strip(),
            int(self.vars["capacity"].get()),
            Decimal(self.vars["rate"].get()),
            self.vars["status"].get(),
            self.vars["description"].get().strip(),
        )
        messagebox.showinfo("Success", "Room added successfully.")
        self.clear_form()
        self.refresh_rooms()

    def update_room(self) -> None:
        if self.selected_room_id is None:
            messagebox.showerror("No Selection", "Select a room record first.")
            return
        errors = self.validate()
        if errors:
            messagebox.showerror("Validation Error", join_errors(errors))
            return
        self.db.update_room(
            self.selected_room_id,
            self.vars["room_number"].get().strip(),
            self.vars["room_type"].get().strip(),
            int(self.vars["capacity"].get()),
            Decimal(self.vars["rate"].get()),
            self.vars["status"].get(),
            self.vars["description"].get().strip(),
        )
        messagebox.showinfo("Success", "Room updated successfully.")
        self.refresh_rooms()

    def clear_form(self) -> None:
        self.selected_room_id = None
        self.vars["room_number"].set("")
        self.vars["room_type"].set("")
        self.vars["capacity"].set("2")
        self.vars["rate"].set("100.00")
        self.vars["status"].set("available")
        self.vars["description"].set("")

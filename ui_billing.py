"""Billing and invoice interface."""

from __future__ import annotations

import tkinter as tk
from decimal import Decimal
from tkinter import ttk, messagebox

from config import DEFAULT_TAX_RATE
from utils import format_currency, join_errors, validate_non_negative_number, validate_required


class BillingFrame(ttk.Frame):
    def __init__(self, master, db, get_current_user) -> None:
        super().__init__(master, padding=12)
        self.db = db
        self.get_current_user = get_current_user
        self.reservation_map: dict[str, int] = {}

        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=1)

        self._build_actions()
        self._build_invoices_table()
        self.refresh_reservations()
        self.refresh_invoices()

    def _build_actions(self) -> None:
        wrapper = ttk.LabelFrame(self, text="Reservation Billing", padding=12)
        wrapper.grid(row=0, column=0, sticky="nsew", padx=(0, 12), pady=(0, 12))
        wrapper.columnconfigure(1, weight=1)

        self.reservation_var = tk.StringVar()
        self.tax_rate_var = tk.StringVar(value=str(DEFAULT_TAX_RATE))
        self.service_name_var = tk.StringVar()
        self.service_cost_var = tk.StringVar(value="0.00")

        ttk.Label(wrapper, text="Reservation").grid(row=0, column=0, sticky="w", pady=4)
        self.reservation_combo = ttk.Combobox(wrapper, textvariable=self.reservation_var, state="readonly")
        self.reservation_combo.grid(row=0, column=1, sticky="ew", pady=4)
        ttk.Button(wrapper, text="Reload Reservations", command=self.refresh_reservations).grid(row=0, column=2, padx=(8, 0))

        ttk.Label(wrapper, text="Service Name").grid(row=1, column=0, sticky="w", pady=4)
        ttk.Entry(wrapper, textvariable=self.service_name_var).grid(row=1, column=1, sticky="ew", pady=4)
        ttk.Label(wrapper, text="Service Cost").grid(row=2, column=0, sticky="w", pady=4)
        ttk.Entry(wrapper, textvariable=self.service_cost_var).grid(row=2, column=1, sticky="ew", pady=4)
        ttk.Button(wrapper, text="Add Service", command=self.add_service).grid(row=2, column=2, padx=(8, 0))

        ttk.Label(wrapper, text="Tax Rate").grid(row=3, column=0, sticky="w", pady=4)
        ttk.Entry(wrapper, textvariable=self.tax_rate_var).grid(row=3, column=1, sticky="ew", pady=4)

        button_row = ttk.Frame(wrapper)
        button_row.grid(row=4, column=0, columnspan=3, sticky="ew", pady=(12, 0))
        ttk.Button(button_row, text="Preview Invoice", command=self.preview_invoice).pack(side="left")
        ttk.Button(button_row, text="Generate Invoice", command=self.generate_invoice).pack(side="left", padx=8)

        self.preview_text = tk.Text(wrapper, width=60, height=16, state="disabled")
        self.preview_text.grid(row=5, column=0, columnspan=3, sticky="nsew", pady=(12, 0))
        wrapper.rowconfigure(5, weight=1)

    def _build_invoices_table(self) -> None:
        table = ttk.LabelFrame(self, text="Stored Invoices", padding=12)
        table.grid(row=0, column=1, rowspan=2, sticky="nsew")
        table.columnconfigure(0, weight=1)
        table.rowconfigure(0, weight=1)

        columns = ("invoice_id", "guest_name", "room_number", "subtotal", "services_total", "tax_amount", "total_amount", "created_at")
        self.tree = ttk.Treeview(table, columns=columns, show="headings", height=18)
        for col, width in {
            "invoice_id": 80,
            "guest_name": 150,
            "room_number": 90,
            "subtotal": 90,
            "services_total": 100,
            "tax_amount": 90,
            "total_amount": 100,
            "created_at": 145,
        }.items():
            self.tree.heading(col, text=col.replace("_", " ").title())
            self.tree.column(col, width=width, anchor="w")
        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(table, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=0, column=1, sticky="ns")

    def refresh_reservations(self) -> None:
        records = self.db.get_reservations()
        self.reservation_map = {
            f"#{record['reservation_id']} - {record['guest_name']} / Room {record['room_number']} ({record['check_in']} to {record['check_out']})": record["reservation_id"]
            for record in records
        }
        self.reservation_combo["values"] = list(self.reservation_map.keys())

    def refresh_invoices(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        for invoice in self.db.get_invoices():
            self.tree.insert(
                "",
                "end",
                values=(
                    invoice["invoice_id"],
                    invoice["guest_name"],
                    invoice["room_number"],
                    invoice["subtotal"],
                    invoice["services_total"],
                    invoice["tax_amount"],
                    invoice["total_amount"],
                    invoice["created_at"],
                ),
            )

    def _selected_reservation_id(self) -> int | None:
        return self.reservation_map.get(self.reservation_var.get())

    def _tax_rate(self) -> Decimal | None:
        errors = validate_non_negative_number(self.tax_rate_var.get(), "Tax Rate")
        if errors:
            messagebox.showerror("Validation Error", join_errors(errors))
            return None
        return Decimal(self.tax_rate_var.get())

    def add_service(self) -> None:
        errors = validate_required({"Reservation": self.reservation_var.get(), "Service Name": self.service_name_var.get(), "Service Cost": self.service_cost_var.get()})
        errors.extend(validate_non_negative_number(self.service_cost_var.get(), "Service Cost"))
        if errors:
            messagebox.showerror("Validation Error", join_errors(errors))
            return
        reservation_id = self._selected_reservation_id()
        self.db.add_service(reservation_id, self.service_name_var.get().strip(), Decimal(self.service_cost_var.get()))
        messagebox.showinfo("Success", "Service added to reservation.")
        self.service_name_var.set("")
        self.service_cost_var.set("0.00")
        self.preview_invoice()

    def preview_invoice(self) -> None:
        reservation_id = self._selected_reservation_id()
        if reservation_id is None:
            messagebox.showerror("Validation Error", "Select a reservation first.")
            return
        tax_rate = self._tax_rate()
        if tax_rate is None:
            return
        preview = self.db.calculate_invoice_preview(reservation_id, tax_rate)
        reservation = preview["reservation"]
        services = preview["services"]
        breakdown = preview["breakdown"]

        lines = [
            "INVOICE PREVIEW",
            f"Reservation ID: {reservation['reservation_id']}",
            f"Guest: {reservation['guest_name']}",
            f"Room: {reservation['room_number']} ({reservation['room_type']})",
            f"Stay: {reservation['check_in']} to {reservation['check_out']} ({breakdown.nights} nights)",
            "",
            f"Room charge: {format_currency(breakdown.room_charge)}",
            "Services:",
        ]
        if services:
            lines.extend([f"  - {service['service_name']}: {format_currency(service['cost'])}" for service in services])
        else:
            lines.append("  - No additional services")
        lines.extend(
            [
                "",
                f"Services total: {format_currency(breakdown.services_total)}",
                f"Subtotal: {format_currency(breakdown.subtotal)}",
                f"Tax ({tax_rate * 100}%): {format_currency(breakdown.tax_amount)}",
                f"Total amount: {format_currency(breakdown.total_amount)}",
            ]
        )
        self.preview_text.configure(state="normal")
        self.preview_text.delete("1.0", "end")
        self.preview_text.insert("1.0", "\n".join(lines))
        self.preview_text.configure(state="disabled")

    def generate_invoice(self) -> None:
        reservation_id = self._selected_reservation_id()
        if reservation_id is None:
            messagebox.showerror("Validation Error", "Select a reservation first.")
            return
        tax_rate = self._tax_rate()
        if tax_rate is None:
            return
        current_user = self.get_current_user()
        invoice_id = self.db.generate_invoice(reservation_id, tax_rate, current_user["user_id"] if current_user else None)
        messagebox.showinfo("Success", f"Invoice #{invoice_id} generated successfully.")
        self.preview_invoice()
        self.refresh_invoices()

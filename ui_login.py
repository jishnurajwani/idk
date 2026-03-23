"""Login screen for the application."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox

from utils import join_errors, validate_required


class LoginFrame(ttk.Frame):
    def __init__(self, master, on_login) -> None:
        super().__init__(master, padding=24)
        self.on_login = on_login
        self.columnconfigure(0, weight=1)

        card = ttk.Frame(self, padding=24)
        card.grid(row=0, column=0, sticky="nsew")
        card.columnconfigure(1, weight=1)

        ttk.Label(card, text="Hotel Management System", font=("Segoe UI", 20, "bold")).grid(
            row=0, column=0, columnspan=2, pady=(0, 8)
        )
        ttk.Label(card, text="Please sign in to continue.").grid(row=1, column=0, columnspan=2, pady=(0, 20))

        ttk.Label(card, text="Username").grid(row=2, column=0, sticky="w", pady=4)
        self.username_var = tk.StringVar()
        ttk.Entry(card, textvariable=self.username_var, width=30).grid(row=2, column=1, sticky="ew", pady=4)

        ttk.Label(card, text="Password").grid(row=3, column=0, sticky="w", pady=4)
        self.password_var = tk.StringVar()
        password_entry = ttk.Entry(card, textvariable=self.password_var, width=30, show="•")
        password_entry.grid(row=3, column=1, sticky="ew", pady=4)
        password_entry.bind("<Return>", lambda _event: self.submit())

        ttk.Button(card, text="Login", command=self.submit).grid(row=4, column=0, columnspan=2, sticky="ew", pady=(20, 0))

        ttk.Label(
            card,
            text="Default manager login: admin / admin123",
            foreground="#666666",
        ).grid(row=5, column=0, columnspan=2, pady=(12, 0))

    def submit(self) -> None:
        errors = validate_required(
            {
                "Username": self.username_var.get(),
                "Password": self.password_var.get(),
            }
        )
        if errors:
            messagebox.showerror("Validation Error", join_errors(errors))
            return
        self.on_login(self.username_var.get().strip(), self.password_var.get())

import re

import bcrypt
import customtkinter as ctk
from tkinter import messagebox

from database import register_user
from encryption import generate_salt
from password_strength import check_strength

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MIN_MASTER_LENGTH = 8
MIN_STRENGTH_SCORE = 3  # "Good"


class RegisterFrame(ctk.CTkFrame):
    def __init__(self, master, on_back):
        super().__init__(master, fg_color="transparent")
        self.on_back = on_back

        ctk.CTkLabel(self, text="Create Account", font=("Arial", 28, "bold")).pack(pady=20)

        self.username_entry = self._entry("Username")
        self.email_entry = self._entry("Email")
        self.password_entry = self._entry("Master Password", show="*")
        self.confirm_entry = self._entry("Confirm Password", show="*")

        ctk.CTkLabel(
            self,
            text="Your master password encrypts your vault and cannot be recovered.",
            text_color="gray", wraplength=400,
        ).pack(pady=5)

        ctk.CTkButton(self, text="Register", command=self.on_register, width=250).pack(pady=15)
        ctk.CTkButton(
            self, text="Back to login", command=self.on_back,
            width=250, fg_color="transparent", border_width=1,
        ).pack()

    def _entry(self, placeholder, show=None):
        kwargs = {"show": show} if show else {}
        entry = ctk.CTkEntry(self, width=300, placeholder_text=placeholder, **kwargs)
        entry.pack(pady=8)
        return entry

    def on_register(self):
        username = self.username_entry.get().strip()
        email = self.email_entry.get().strip()
        password = self.password_entry.get()
        confirm = self.confirm_entry.get()

        if not all([username, email, password, confirm]):
            return self._error("Please fill all fields.")
        if not EMAIL_RE.match(email):
            return self._error("Please enter a valid email address.")
        if password != confirm:
            return self._error("Passwords do not match.")
        if len(password) < MIN_MASTER_LENGTH:
            return self._error(f"Master password must be at least {MIN_MASTER_LENGTH} characters.")
        if len(password.encode()) > 72:
            return self._error("Master password must be at most 72 bytes (bcrypt limit).")

        score, _ = check_strength(password)
        if score < MIN_STRENGTH_SCORE:
            return self._error("Master password is too weak. Add length, mixed case, digits or symbols.")

        password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        salt = generate_salt()

        if register_user(username, email, password_hash, salt):
            messagebox.showinfo("Success", "Registration successful. Please log in.")
            self.on_back()
        else:
            self._error("Username or email already exists.")

    def _error(self, message):
        messagebox.showerror("Error", message)

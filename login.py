import bcrypt
import customtkinter as ctk
from tkinter import messagebox

from database import get_user
from encryption import Vault


class LoginFrame(ctk.CTkFrame):
    def __init__(self, master, on_login_success, on_show_register):
        super().__init__(master, fg_color="transparent")
        self.on_login_success = on_login_success

        ctk.CTkLabel(self, text="Login", font=("Arial", 30, "bold")).pack(pady=25)

        self.username_entry = ctk.CTkEntry(self, width=300, placeholder_text="Username")
        self.username_entry.pack(pady=10)

        self.password_entry = ctk.CTkEntry(
            self, width=300, placeholder_text="Master Password", show="*"
        )
        self.password_entry.pack(pady=10)
        self.password_entry.bind("<Return>", lambda e: self.login())

        ctk.CTkButton(self, text="Login", command=self.login, width=250).pack(pady=20)
        ctk.CTkButton(
            self, text="Create an account", command=on_show_register,
            width=250, fg_color="transparent", border_width=1,
        ).pack()

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showerror("Error", "Please fill all fields.")
            return

        user = get_user(username)
        valid = False
        if user is not None:
            try:
                valid = bcrypt.checkpw(password.encode(), user["password_hash"].encode())
            except ValueError:
                valid = False

        # Same message for unknown user and wrong password, so usernames can't be probed
        if not valid:
            messagebox.showerror("Error", "Invalid username or master password.")
            return

        vault = Vault(password, user["salt"])
        self.password_entry.delete(0, "end")
        self.on_login_success(user, vault)

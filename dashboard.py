import customtkinter as ctk
import pyperclip
from cryptography.fernet import InvalidToken
from tkinter import messagebox

from backup import create_backup
from database import (
    add_entry, delete_entry, get_entries, get_entry, update_entry,
)
from password_generator import generate_password
from password_strength import check_strength

CLIPBOARD_CLEAR_MS = 30_000
STRENGTH_COLORS = {
    "Weak": "#ff5555", "Fair": "#ffb86c", "Good": "#f1fa8c", "Strong": "#50fa7b",
}


class DashboardFrame(ctk.CTkFrame):
    def __init__(self, master, user, vault, on_logout):
        super().__init__(master, fg_color="transparent")
        self.user = user
        self.user_id = user["id"]
        self.vault = vault
        self.on_logout = on_logout
        self.editing_id = None

        self._build_header()
        self._build_form()
        self._build_list()
        self.refresh_list()

    # ---------- UI construction ----------

    def _build_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(15, 0))

        ctk.CTkLabel(header, text="🔐 Secure Password Manager",
                     font=("Arial", 26, "bold")).pack(side="left")
        ctk.CTkButton(header, text="Logout", width=90, fg_color="gray40",
                      command=self.on_logout).pack(side="right", padx=5)
        ctk.CTkButton(header, text="Backup", width=90,
                      command=self.on_backup).pack(side="right", padx=5)

        ctk.CTkLabel(self, text=f"Welcome, {self.user['username']}",
                     font=("Arial", 16)).pack(pady=(5, 0))

    def _build_form(self):
        form = ctk.CTkFrame(self)
        form.pack(padx=20, pady=10, fill="x")

        self.website_entry = self._labeled_entry(form, 0, "Website")
        self.username_entry = self._labeled_entry(form, 1, "Username")
        self.password_entry = self._labeled_entry(form, 2, "Password", show="*")
        self.notes_entry = self._labeled_entry(form, 3, "Notes")

        self.show_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(form, text="Show", variable=self.show_var,
                        command=self._toggle_password).grid(row=2, column=2, padx=10)

        self.password_entry.bind("<KeyRelease>", lambda e: self._update_strength())
        self.strength_label = ctk.CTkLabel(form, text="")
        self.strength_label.grid(row=4, column=1, sticky="w")

        buttons = ctk.CTkFrame(form, fg_color="transparent")
        buttons.grid(row=5, column=0, columnspan=3, pady=12)
        ctk.CTkButton(buttons, text="Generate Password",
                      command=self.fill_generated).pack(side="left", padx=8)
        self.save_btn = ctk.CTkButton(buttons, text="Save Password", command=self.on_save)
        self.save_btn.pack(side="left", padx=8)
        ctk.CTkButton(buttons, text="Clear", fg_color="gray40",
                      command=self.clear_form).pack(side="left", padx=8)

    def _labeled_entry(self, parent, row, label, show=None):
        ctk.CTkLabel(parent, text=label).grid(row=row, column=0, padx=20, pady=8, sticky="w")
        kwargs = {"show": show} if show else {}
        entry = ctk.CTkEntry(parent, width=300, **kwargs)
        entry.grid(row=row, column=1, pady=8, sticky="w")
        return entry

    def _build_list(self):
        ctk.CTkLabel(self, text="Saved Passwords",
                     font=("Arial", 20, "bold")).pack(pady=(5, 0))

        search_row = ctk.CTkFrame(self, fg_color="transparent")
        search_row.pack(fill="x", padx=20)
        self.search_entry = ctk.CTkEntry(search_row, width=400,
                                         placeholder_text="Search website or username")
        self.search_entry.pack(side="left")
        self.search_entry.bind("<KeyRelease>", lambda e: self.refresh_list())

        self.status_label = ctk.CTkLabel(search_row, text="", text_color="gray")
        self.status_label.pack(side="left", padx=15)

        self.list_frame = ctk.CTkScrollableFrame(self, width=820, height=220)
        self.list_frame.pack(padx=20, pady=10, fill="both", expand=True)

    # ---------- Form actions ----------

    def _toggle_password(self):
        self.password_entry.configure(show="" if self.show_var.get() else "*")

    def _update_strength(self):
        password = self.password_entry.get()
        if not password:
            self.strength_label.configure(text="")
            return
        _, label = check_strength(password)
        self.strength_label.configure(text=f"Strength: {label}",
                                      text_color=STRENGTH_COLORS[label])

    def fill_generated(self):
        self.password_entry.delete(0, "end")
        self.password_entry.insert(0, generate_password(16))
        self._update_strength()

    def clear_form(self):
        for entry in (self.website_entry, self.username_entry,
                      self.password_entry, self.notes_entry):
            entry.delete(0, "end")
        self.editing_id = None
        self.save_btn.configure(text="Save Password")
        self.show_var.set(False)
        self.password_entry.configure(show="*")
        self.strength_label.configure(text="")

    def on_save(self):
        website = self.website_entry.get().strip()
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        notes = self.notes_entry.get().strip()

        if not website or not username or not password:
            messagebox.showerror("Error", "Website, username and password are required.",
                                 parent=self)
            return

        enc_password = self.vault.encrypt(password)
        enc_notes = self.vault.encrypt(notes)

        if self.editing_id is None:
            add_entry(self.user_id, website, username, enc_password, enc_notes)
        else:
            update_entry(self.user_id, self.editing_id, website, username,
                         enc_password, enc_notes)

        self.clear_form()
        self.refresh_list()
        self._set_status("Saved.")

    # ---------- List actions ----------

    def refresh_list(self):
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        rows = get_entries(self.user_id, self.search_entry.get().strip())
        if not rows:
            ctk.CTkLabel(self.list_frame, text="No saved passwords.",
                         text_color="gray").pack(pady=10)
            return

        for row in rows:
            item = ctk.CTkFrame(self.list_frame)
            item.pack(fill="x", pady=4, padx=4)

            ctk.CTkLabel(item, text=row["website"],
                         font=("Arial", 14, "bold")).pack(side="left", padx=10, pady=8)
            ctk.CTkLabel(item, text=row["username"]).pack(side="left", padx=10)

            entry_id = row["id"]
            ctk.CTkButton(item, text="Delete", width=70, fg_color="firebrick",
                          command=lambda i=entry_id: self.on_delete(i)).pack(side="right", padx=5)
            ctk.CTkButton(item, text="Edit", width=60,
                          command=lambda i=entry_id: self.on_edit(i)).pack(side="right", padx=5)
            ctk.CTkButton(item, text="Copy", width=60,
                          command=lambda i=entry_id: self.on_copy(i)).pack(side="right", padx=5)

    def _decrypt_entry(self, entry_id):
        row = get_entry(self.user_id, entry_id)
        if row is None:
            return None
        try:
            return row, self.vault.decrypt(row["password"]), self.vault.decrypt(row["notes"])
        except InvalidToken:
            messagebox.showerror("Error", "Could not decrypt this entry.", parent=self)
            return None

    def on_copy(self, entry_id):
        result = self._decrypt_entry(entry_id)
        if result is None:
            return
        _, password, _ = result
        try:
            pyperclip.copy(password)
        except pyperclip.PyperclipException:
            messagebox.showerror("Error", "Clipboard is not available.", parent=self)
            return
        self.after(CLIPBOARD_CLEAR_MS, lambda: self._clear_clipboard(password))
        self._set_status("Copied. Clipboard clears in 30 seconds.")

    def _clear_clipboard(self, password):
        try:
            # Only clear if the clipboard still holds our password
            if pyperclip.paste() == password:
                pyperclip.copy("")
        except pyperclip.PyperclipException:
            pass

    def on_edit(self, entry_id):
        result = self._decrypt_entry(entry_id)
        if result is None:
            return
        row, password, notes = result

        self.clear_form()
        self.website_entry.insert(0, row["website"])
        self.username_entry.insert(0, row["username"])
        self.password_entry.insert(0, password)
        self.notes_entry.insert(0, notes)
        self.editing_id = entry_id
        self.save_btn.configure(text="Update Password")
        self._update_strength()

    def on_delete(self, entry_id):
        if not messagebox.askyesno("Confirm", "Delete this password?", parent=self):
            return
        delete_entry(self.user_id, entry_id)
        if self.editing_id == entry_id:
            self.clear_form()
        self.refresh_list()
        self._set_status("Deleted.")

    def on_backup(self):
        try:
            path = create_backup()
        except OSError as e:
            messagebox.showerror("Error", f"Backup failed: {e}", parent=self)
            return
        messagebox.showinfo("Backup", f"Backup saved to:\n{path}", parent=self)

    def _set_status(self, text):
        self.status_label.configure(text=text)

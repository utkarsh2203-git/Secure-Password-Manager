import customtkinter as ctk

from dashboard import DashboardFrame
from database import create_database
from login import LoginFrame
from register import RegisterFrame


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("Secure Password Manager")
        self.resizable(False, False)
        self.current = None
        self.show_login()

    def _swap(self, frame):
        if self.current is not None:
            self.current.destroy()
        self.current = frame
        frame.pack(fill="both", expand=True)

    def show_login(self):
        self.geometry("500x450")
        self._swap(LoginFrame(self, self.on_login, self.show_register))

    def show_register(self):
        self.geometry("500x600")
        self._swap(RegisterFrame(self, self.show_login))

    def on_login(self, user, vault):
        self.geometry("900x750")
        self._swap(DashboardFrame(self, user, vault, self.show_login))


if __name__ == "__main__":
    create_database()
    App().mainloop()

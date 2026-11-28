import tkinter as tk
from frontend.config import COLORS, FONTS


class AppSidebar(tk.Frame):
    """Barra lateral fija con navegación entre vistas."""

    def __init__(self, master, on_navigate):
        super().__init__(master, bg=COLORS["sidebar_bg"], width=190)
        self.pack_propagate(False)
        self.on_navigate = on_navigate
        self.buttons = {}

        # Título
        tk.Label(
            self,
            text="🐾 Veterinaria",
            bg=COLORS["sidebar_bg"],
            fg="white",
            font=FONTS["title"],
            pady=20,
        ).pack(fill="x")

        # Separador
        tk.Frame(self, bg=COLORS["sidebar_btn"], height=1).pack(fill="x", padx=10, pady=5)

        # Items de navegación
        nav_items = [
            ("👥  Clientes",   "clientes"),
            ("💉  Servicios",  "servicios"),
            ("📋  Consultas",  "consultas"),
        ]

        for text, key in nav_items:
            btn = tk.Button(
                self,
                text=text,
                bg=COLORS["sidebar_btn"],
                fg="white",
                font=FONTS["button"],
                anchor="w",
                padx=15,
                pady=10,
                relief="flat",
                cursor="hand2",
                command=lambda k=key: self.on_navigate(k),
            )
            btn.pack(fill="x", padx=10, pady=3)
            self.buttons[key] = btn

    def set_active_button(self, view_name: str):
        for key, btn in self.buttons.items():
            color = COLORS["sidebar_btn_active"] if key == view_name else COLORS["sidebar_btn"]
            btn.configure(bg=color)

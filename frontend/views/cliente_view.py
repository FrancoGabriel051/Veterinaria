import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional

from frontend.services.cliente_service import ClienteService
from frontend.config import COLORS, FONTS


class ClienteView(tk.Frame):
    """Vista de gestión de clientes con formulario y listado."""

    def __init__(self, master):
        super().__init__(master, bg=COLORS["content_bg"])
        self._selected_id: Optional[int] = None
        self._clientes_data: dict = {}
        self._build_ui()
        self.load_data()

    def _build_ui(self):
        # Título de sección
        tk.Label(
            self, text="Gestión de Clientes",
            font=FONTS["title"], bg=COLORS["content_bg"], fg=COLORS["text_dark"]
        ).pack(anchor="w", padx=20, pady=(15, 8))

        main = tk.Frame(self, bg=COLORS["content_bg"])
        main.pack(fill="both", expand=True, padx=20, pady=(0, 15))

        # ── Columna izquierda: formulario ──
        form_frame = tk.LabelFrame(
            main, text="  Datos del cliente  ",
            font=FONTS["small"], bg=COLORS["card_bg"], fg=COLORS["text_dark"],
            padx=15, pady=12, relief="solid", bd=1
        )
        form_frame.pack(side="left", fill="y", padx=(0, 10))

        fields = [
            ("Nombre completo *", "nombre"),
            ("DNI *",             "dni"),
            ("Teléfono",          "telefono"),
            ("Email",             "email"),
            ("Nombre mascota",    "mascota_nombre"),
            ("Especie",           "mascota_especie"),
            ("Estado",            "estado"),
        ]
        self._entries: dict = {}
        for label_text, key in fields:
            tk.Label(
                form_frame, text=label_text, font=FONTS["small"],
                bg=COLORS["card_bg"], fg=COLORS["text_muted"], anchor="w"
            ).pack(fill="x", pady=(6, 1))
            entry = tk.Entry(form_frame, font=FONTS["body"], relief="solid", bd=1)
            entry.pack(fill="x", ipady=4)
            self._entries[key] = entry

        btn_frame = tk.Frame(form_frame, bg=COLORS["card_bg"])
        btn_frame.pack(fill="x", pady=(12, 4))

        self._btn_save = tk.Button(
            btn_frame, text="💾 Guardar", font=FONTS["button"],
            bg=COLORS["primary"], fg="white", relief="flat",
            padx=10, pady=5, cursor="hand2", command=self._save
        )
        self._btn_save.pack(side="left", padx=(0, 6))

        tk.Button(
            btn_frame, text="✕ Limpiar", font=FONTS["button"],
            bg=COLORS["text_muted"], fg="white", relief="flat",
            padx=10, pady=5, cursor="hand2", command=self._clear
        ).pack(side="left")

        self._status_label = tk.Label(
            form_frame, text="", font=FONTS["small"],
            bg=COLORS["card_bg"], wraplength=230, justify="left"
        )
        self._status_label.pack(fill="x", pady=4)

        # ── Columna derecha: listado ──
        list_frame = tk.LabelFrame(
            main, text="  Lista de clientes  ",
            font=FONTS["small"], bg=COLORS["card_bg"], fg=COLORS["text_dark"],
            padx=10, pady=10, relief="solid", bd=1
        )
        list_frame.pack(side="left", fill="both", expand=True)

        columns = ("id", "nombre", "dni", "telefono", "mascota", "especie", "estado")
        self._tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=16)

        for col, heading, width in [
            ("id",       "ID",       45),
            ("nombre",   "Nombre",  160),
            ("dni",      "DNI",      85),
            ("telefono", "Teléfono", 100),
            ("mascota",  "Mascota",  110),
            ("especie",  "Especie",   90),
            ("estado",   "Estado",    80),
        ]:
            self._tree.heading(col, text=heading)
            self._tree.column(col, width=width, anchor="center")

        sb = ttk.Scrollbar(list_frame, orient="vertical", command=self._tree.yview)
        self._tree.configure(yscrollcommand=sb.set)
        self._tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self._tree.bind("<<TreeviewSelect>>", self._on_select)

        action_frame = tk.Frame(list_frame, bg=COLORS["card_bg"])
        action_frame.pack(fill="x", pady=(8, 0))

        tk.Button(
            action_frame, text="✏️ Editar", font=FONTS["small"],
            bg=COLORS["warning"], fg="white", relief="flat",
            padx=8, pady=4, cursor="hand2", command=self._populate_form
        ).pack(side="left", padx=(0, 5))

        tk.Button(
            action_frame, text="🗑️ Eliminar", font=FONTS["small"],
            bg=COLORS["danger"], fg="white", relief="flat",
            padx=8, pady=4, cursor="hand2", command=self._delete
        ).pack(side="left")

        tk.Button(
            action_frame, text="🔄 Actualizar", font=FONTS["small"],
            bg=COLORS["primary"], fg="white", relief="flat",
            padx=8, pady=4, cursor="hand2", command=self.load_data
        ).pack(side="right")

    # ── Carga de datos ──

    def load_data(self):
        for item in self._tree.get_children():
            self._tree.delete(item)

        clientes, err = ClienteService.get_all()
        if err:
            self._set_status(err, error=True)
            return

        self._clientes_data = {}
        for c in (clientes or []):
            self._clientes_data[str(c["id"])] = c
            self._tree.insert("", "end", iid=str(c["id"]), values=(
                c["id"],
                c["nombre"],
                c["dni"],
                c["telefono"] or "-",
                c["mascota_nombre"] or "-",
                c["mascota_especie"] or "-",
                c["estado"] or "ACTIVO",
            ))

    def _on_select(self, event):
        selected = self._tree.selection()
        if selected:
            self._selected_id = int(selected[0])

    def _populate_form(self):
        selected = self._tree.selection()
        if not selected:
            messagebox.showwarning("Atención", "Seleccioná un cliente de la lista primero.")
            return

        iid = selected[0]
        self._selected_id = int(iid)
        c = self._clientes_data.get(iid, {})

        mapping = {
            "nombre":          c.get("nombre", ""),
            "dni":             c.get("dni", ""),
            "telefono":        c.get("telefono") or "",
            "email":           c.get("email") or "",
            "mascota_nombre":  c.get("mascota_nombre") or "",
            "mascota_especie": c.get("mascota_especie") or "",
            "estado":          c.get("estado", "ACTIVO"),
        }
        for key, entry in self._entries.items():
            entry.delete(0, "end")
            entry.insert(0, mapping.get(key, ""))

        self._btn_save.configure(text="💾 Actualizar")
        self._set_status(f"Editando cliente #{self._selected_id}")

    def _save(self):
        nombre   = self._entries["nombre"].get().strip()
        dni      = self._entries["dni"].get().strip()
        telefono = self._entries["telefono"].get().strip()
        email    = self._entries["email"].get().strip()
        m_nombre = self._entries["mascota_nombre"].get().strip()
        m_esp    = self._entries["mascota_especie"].get().strip()
        estado   = self._entries["estado"].get().strip() or "ACTIVO"

        if not nombre or not dni:
            self._set_status("Nombre y DNI son obligatorios.", error=True)
            return

        if self._selected_id is None:
            _, err = ClienteService.create(
                nombre, dni, telefono, email, m_nombre, m_esp, estado
            )
            msg = "Cliente registrado correctamente."
        else:
            _, err = ClienteService.update(
                self._selected_id, nombre, dni, telefono, email,
                m_nombre, m_esp, estado
            )
            msg = "Cliente actualizado correctamente."

        if err:
            self._set_status(err, error=True)
            return

        self._set_status(msg)
        self._clear()
        self.load_data()

    def _delete(self):
        selected = self._tree.selection()
        if not selected:
            messagebox.showwarning("Atención", "Seleccioná un cliente de la lista primero.")
            return

        cliente_id = int(selected[0])
        if not messagebox.askyesno("Confirmar", f"¿Eliminar cliente #{cliente_id}?"):
            return

        ok, err = ClienteService.delete(cliente_id)
        if not ok:
            messagebox.showerror("Error", err or "No se pudo eliminar.")
            return

        self._set_status("Cliente eliminado.")
        self._clear()
        self.load_data()

    def _clear(self):
        for entry in self._entries.values():
            entry.delete(0, "end")
        self._selected_id = None
        self._btn_save.configure(text="💾 Guardar")

    def _set_status(self, msg: str, error: bool = False):
        self._status_label.configure(
            text=msg,
            fg=COLORS["status_err"] if error else COLORS["status_ok"]
        )

    def refresh(self):
        self.load_data()

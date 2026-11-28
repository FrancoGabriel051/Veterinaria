import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional

from frontend.services.servicio_service import ServicioService
from frontend.config import COLORS, FONTS


class ServicioView(tk.Frame):
    """Vista de gestión de servicios/productos con formulario y listado."""

    def __init__(self, master):
        super().__init__(master, bg=COLORS["content_bg"])
        self._selected_id: Optional[int] = None
        self._servicios_data: dict = {}
        self._build_ui()
        self.load_data()

    def _build_ui(self):
        tk.Label(
            self, text="Gestión de Servicios / Productos",
            font=FONTS["title"], bg=COLORS["content_bg"], fg=COLORS["text_dark"]
        ).pack(anchor="w", padx=20, pady=(15, 8))

        main = tk.Frame(self, bg=COLORS["content_bg"])
        main.pack(fill="both", expand=True, padx=20, pady=(0, 15))

        # ── Formulario ──
        form_frame = tk.LabelFrame(
            main, text="  Datos del servicio  ",
            font=FONTS["small"], bg=COLORS["card_bg"], fg=COLORS["text_dark"],
            padx=15, pady=12, relief="solid", bd=1
        )
        form_frame.pack(side="left", fill="y", padx=(0, 10))

        fields = [
            ("Nombre *",        "nombre"),
            ("Descripción",     "descripcion"),
            ("Precio ($) *",    "precio"),
            ("Stock (unid.) *", "stock"),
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

        # ── Listado ──
        list_frame = tk.LabelFrame(
            main, text="  Catálogo de servicios  ",
            font=FONTS["small"], bg=COLORS["card_bg"], fg=COLORS["text_dark"],
            padx=10, pady=10, relief="solid", bd=1
        )
        list_frame.pack(side="left", fill="both", expand=True)

        columns = ("id", "nombre", "descripcion", "precio", "stock")
        self._tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=16)

        for col, heading, width in [
            ("id",          "ID",          45),
            ("nombre",      "Nombre",     180),
            ("descripcion", "Descripción", 220),
            ("precio",      "Precio",       80),
            ("stock",       "Stock",        70),
        ]:
            self._tree.heading(col, text=heading)
            self._tree.column(col, width=width, anchor="center" if col != "descripcion" else "w")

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

    def load_data(self):
        for item in self._tree.get_children():
            self._tree.delete(item)

        servicios, err = ServicioService.get_all()
        if err:
            self._set_status(err, error=True)
            return

        self._servicios_data = {}
        for s in (servicios or []):
            self._servicios_data[str(s["id"])] = s
            self._tree.insert("", "end", iid=str(s["id"]), values=(
                s["id"],
                s["nombre"],
                s["descripcion"] or "-",
                f"${s['precio']:.2f}",
                s["stock"],
            ))

    def _on_select(self, event):
        selected = self._tree.selection()
        if selected:
            self._selected_id = int(selected[0])

    def _populate_form(self):
        selected = self._tree.selection()
        if not selected:
            messagebox.showwarning("Atención", "Seleccioná un servicio de la lista primero.")
            return

        iid = selected[0]
        self._selected_id = int(iid)
        s = self._servicios_data.get(iid, {})

        mapping = {
            "nombre":      s.get("nombre", ""),
            "descripcion": s.get("descripcion") or "",
            "precio":      str(s.get("precio", "")),
            "stock":       str(s.get("stock", "")),
        }
        for key, entry in self._entries.items():
            entry.delete(0, "end")
            entry.insert(0, mapping.get(key, ""))

        self._btn_save.configure(text="💾 Actualizar")
        self._set_status(f"Editando servicio #{self._selected_id}")

    def _save(self):
        nombre      = self._entries["nombre"].get().strip()
        descripcion = self._entries["descripcion"].get().strip()
        precio_str  = self._entries["precio"].get().strip()
        stock_str   = self._entries["stock"].get().strip()

        if not nombre or not precio_str or not stock_str:
            self._set_status("Nombre, precio y stock son obligatorios.", error=True)
            return

        try:
            precio = float(precio_str)
            stock  = int(stock_str)
            if precio <= 0 or stock < 0:
                raise ValueError
        except ValueError:
            self._set_status("Precio > 0 y stock ≥ 0 (enteros).", error=True)
            return

        if self._selected_id is None:
            _, err = ServicioService.create(nombre, descripcion, precio, stock)
            msg = "Servicio registrado correctamente."
        else:
            _, err = ServicioService.update(self._selected_id, nombre, descripcion, precio, stock)
            msg = "Servicio actualizado correctamente."

        if err:
            self._set_status(err, error=True)
            return

        self._set_status(msg)
        self._clear()
        self.load_data()

    def _delete(self):
        selected = self._tree.selection()
        if not selected:
            messagebox.showwarning("Atención", "Seleccioná un servicio de la lista primero.")
            return

        servicio_id = int(selected[0])
        if not messagebox.askyesno("Confirmar", f"¿Eliminar servicio #{servicio_id}?"):
            return

        ok, err = ServicioService.delete(servicio_id)
        if not ok:
            messagebox.showerror("Error", err or "No se pudo eliminar.")
            return

        self._set_status("Servicio eliminado.")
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

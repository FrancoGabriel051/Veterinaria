import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, List, Dict

from frontend.services.cliente_service import ClienteService
from frontend.services.servicio_service import ServicioService
from frontend.services.consulta_service import ConsultaService
from frontend.config import COLORS, FONTS


class ConsultaView(tk.Frame):
    """
    Vista de registro de consultas veterinarias.

    Implementa:
      - Pauta Desafío A: búsqueda de cliente por DNI (Entry + Buscar + Enter)
      - Pauta Desafío B: búsqueda dinámica de servicio por nombre (LIKE %nombre%)
                         con selección de lista si hay múltiples resultados,
                         stock en tiempo real, y cantidad habilitada post-selección.
    """

    def __init__(self, master):
        super().__init__(master, bg=COLORS["content_bg"])
        self._cliente_seleccionado: Optional[Dict] = None
        self._servicio_seleccionado: Optional[Dict] = None
        self._cart_items: List[Dict] = []
        self._resultados_busqueda: List[Dict] = []
        self._build_ui()
        self.load_history()

    # ══════════════════════════════════════════════════════════════════
    # CONSTRUCCIÓN DE LA INTERFAZ
    # ══════════════════════════════════════════════════════════════════

    def _build_ui(self):
        tk.Label(
            self, text="Registro de Consultas",
            font=FONTS["title"], bg=COLORS["content_bg"], fg=COLORS["text_dark"]
        ).pack(anchor="w", padx=20, pady=(15, 8))

        main = tk.Frame(self, bg=COLORS["content_bg"])
        main.pack(fill="both", expand=True, padx=20, pady=(0, 15))

        self._build_left_column(main)
        self._build_right_column(main)

    def _build_left_column(self, parent):
        left = tk.Frame(parent, bg=COLORS["content_bg"])
        left.pack(side="left", fill="y", padx=(0, 10))

        self._build_seccion_cliente(left)
        self._build_seccion_servicio(left)
        self._build_seccion_carrito(left)

    # ── Pauta Desafío A: Buscar cliente por DNI ──────────────────────

    def _build_seccion_cliente(self, parent):
        frame = tk.LabelFrame(
            parent, text="  Paso 1 — Buscar Cliente por DNI  ",
            font=FONTS["small"], bg=COLORS["card_bg"], fg=COLORS["text_dark"],
            padx=12, pady=10, relief="solid", bd=1
        )
        frame.pack(fill="x", pady=(0, 8))

        # Fila de búsqueda
        row = tk.Frame(frame, bg=COLORS["card_bg"])
        row.pack(fill="x")

        tk.Label(row, text="DNI:", font=FONTS["small"],
                 bg=COLORS["card_bg"], fg=COLORS["text_muted"]).pack(side="left")

        self._dni_entry = tk.Entry(row, font=FONTS["body"], width=14, relief="solid", bd=1)
        self._dni_entry.pack(side="left", padx=5, ipady=4)
        # Habilitar búsqueda con Enter (Pauta A)
        self._dni_entry.bind("<Return>", lambda e: self._buscar_cliente())

        tk.Button(
            row, text="🔍 Buscar", font=FONTS["small"],
            bg=COLORS["primary"], fg="white", relief="flat",
            padx=8, pady=4, cursor="hand2",
            command=self._buscar_cliente
        ).pack(side="left")

        # Panel de fijado visual del cliente (Pauta A)
        self._cliente_panel = tk.Frame(frame, bg=COLORS["highlight_ok"], relief="solid", bd=1)
        self._cliente_panel.pack(fill="x", pady=(8, 0))

        self._lbl_cliente = tk.Label(
            self._cliente_panel,
            text="Sin cliente seleccionado",
            font=FONTS["small"], bg=COLORS["highlight_ok"],
            fg=COLORS["text_muted"], anchor="w", padx=10, pady=8, wraplength=290
        )
        self._lbl_cliente.pack(fill="x")

    # ── Pauta Desafío B: Buscar servicio por nombre ───────────────────

    def _build_seccion_servicio(self, parent):
        frame = tk.LabelFrame(
            parent, text="  Paso 2 — Buscar Servicio / Producto  ",
            font=FONTS["small"], bg=COLORS["card_bg"], fg=COLORS["text_dark"],
            padx=12, pady=10, relief="solid", bd=1
        )
        frame.pack(fill="x", pady=(0, 8))

        # Fila de búsqueda
        row = tk.Frame(frame, bg=COLORS["card_bg"])
        row.pack(fill="x")

        tk.Label(row, text="Nombre:", font=FONTS["small"],
                 bg=COLORS["card_bg"], fg=COLORS["text_muted"]).pack(side="left")

        self._srv_entry = tk.Entry(row, font=FONTS["body"], width=14, relief="solid", bd=1)
        self._srv_entry.pack(side="left", padx=5, ipady=4)
        self._srv_entry.bind("<Return>", lambda e: self._buscar_servicio())

        tk.Button(
            row, text="🔍 Buscar", font=FONTS["small"],
            bg=COLORS["primary"], fg="white", relief="flat",
            padx=8, pady=4, cursor="hand2",
            command=self._buscar_servicio
        ).pack(side="left")

        # Listbox de múltiples resultados (Pauta B — se muestra solo si hay >1)
        self._result_frame = tk.Frame(frame, bg=COLORS["card_bg"])
        tk.Label(
            self._result_frame, text="Varios resultados — seleccioná uno:",
            font=FONTS["small"], bg=COLORS["card_bg"], fg=COLORS["text_muted"]
        ).pack(anchor="w")

        self._listbox_srv = tk.Listbox(
            self._result_frame, font=FONTS["small"], height=4,
            relief="solid", bd=1, selectmode="single",
            activestyle="dotbox"
        )
        self._listbox_srv.pack(fill="x")
        self._listbox_srv.bind("<<ListboxSelect>>", self._on_resultado_select)
        # Oculto inicialmente
        self._result_frame.pack_forget()

        # Panel de info del servicio seleccionado (Pauta B — stock en tiempo real)
        self._srv_panel = tk.Frame(frame, bg=COLORS["highlight_info"], relief="solid", bd=1)
        self._srv_panel.pack(fill="x", pady=(8, 0))

        self._lbl_srv_nombre = tk.Label(
            self._srv_panel, text="Sin servicio seleccionado",
            font=FONTS["small"], bg=COLORS["highlight_info"],
            fg=COLORS["text_muted"], anchor="w", padx=10, pady=5
        )
        self._lbl_srv_nombre.pack(fill="x")

        self._lbl_srv_detalle = tk.Label(
            self._srv_panel, text="",
            font=FONTS["small"], bg=COLORS["highlight_info"],
            fg=COLORS["text_dark"], anchor="w", padx=10, pady=2
        )
        self._lbl_srv_detalle.pack(fill="x")

        # Cantidad — deshabilitada hasta seleccionar servicio (Pauta B)
        qty_row = tk.Frame(frame, bg=COLORS["card_bg"])
        qty_row.pack(fill="x", pady=(10, 0))

        tk.Label(qty_row, text="Cantidad:", font=FONTS["small"],
                 bg=COLORS["card_bg"], fg=COLORS["text_muted"]).pack(side="left")

        self._qty_entry = tk.Entry(
            qty_row, font=FONTS["body"], width=7,
            relief="solid", bd=1, state="disabled"
        )
        self._qty_entry.pack(side="left", padx=5, ipady=4)
        self._qty_entry.bind("<Return>", lambda e: self._add_to_cart())

        self._btn_add = tk.Button(
            qty_row, text="➕ Agregar al carrito", font=FONTS["small"],
            bg=COLORS["success"], fg="white", relief="flat",
            padx=8, pady=4, cursor="hand2",
            state="disabled", command=self._add_to_cart
        )
        self._btn_add.pack(side="left")

    # ── Carrito ──────────────────────────────────────────────────────

    def _build_seccion_carrito(self, parent):
        frame = tk.LabelFrame(
            parent, text="  Paso 3 — Carrito  ",
            font=FONTS["small"], bg=COLORS["card_bg"], fg=COLORS["text_dark"],
            padx=12, pady=10, relief="solid", bd=1
        )
        frame.pack(fill="x", pady=(0, 8))

        self._cart_text = tk.Text(
            frame, height=5, font=FONTS["small"],
            relief="solid", bd=1, state="disabled", bg="#fafafa"
        )
        self._cart_text.pack(fill="x")

        self._lbl_total = tk.Label(
            frame, text="Total: $0.00",
            font=FONTS["subtitle"], bg=COLORS["card_bg"], fg=COLORS["text_dark"]
        )
        self._lbl_total.pack(anchor="e", pady=5)

        tk.Label(
            frame, text="Observaciones:", font=FONTS["small"],
            bg=COLORS["card_bg"], fg=COLORS["text_muted"], anchor="w"
        ).pack(fill="x")

        self._obs_entry = tk.Entry(frame, font=FONTS["body"], relief="solid", bd=1)
        self._obs_entry.pack(fill="x", ipady=4, pady=(2, 8))

        btn_row = tk.Frame(frame, bg=COLORS["card_bg"])
        btn_row.pack(fill="x")

        tk.Button(
            btn_row, text="🗑️ Vaciar", font=FONTS["small"],
            bg=COLORS["danger"], fg="white", relief="flat",
            padx=8, pady=5, cursor="hand2", command=self._clear_cart
        ).pack(side="left", padx=(0, 6))

        tk.Button(
            btn_row, text="✅ Confirmar Consulta", font=FONTS["button"],
            bg=COLORS["success"], fg="white", relief="flat",
            padx=10, pady=5, cursor="hand2", command=self._confirm_consulta
        ).pack(side="left")

        self._lbl_consulta_status = tk.Label(
            frame, text="", font=FONTS["small"],
            bg=COLORS["card_bg"], wraplength=300, justify="left"
        )
        self._lbl_consulta_status.pack(fill="x", pady=5)

    # ── Historial (columna derecha) ──────────────────────────────────

    def _build_right_column(self, parent):
        frame = tk.LabelFrame(
            parent, text="  Historial de Consultas  ",
            font=FONTS["small"], bg=COLORS["card_bg"], fg=COLORS["text_dark"],
            padx=10, pady=10, relief="solid", bd=1
        )
        frame.pack(side="left", fill="both", expand=True)

        hdr = tk.Frame(frame, bg=COLORS["card_bg"])
        hdr.pack(fill="x", pady=(0, 8))
        tk.Button(
            hdr, text="🔄 Actualizar historial", font=FONTS["small"],
            bg=COLORS["primary"], fg="white", relief="flat",
            padx=8, pady=4, cursor="hand2", command=self.load_history
        ).pack(side="right")

        columns = ("id", "cliente", "fecha", "total", "servicios")
        self._hist_tree = ttk.Treeview(frame, columns=columns, show="headings", height=22)

        for col, heading, width, anchor in [
            ("id",        "ID",       45,  "center"),
            ("cliente",   "Cliente", 160,  "center"),
            ("fecha",     "Fecha",   140,  "center"),
            ("total",     "Total",    80,  "center"),
            ("servicios", "Servicios detallados", 350, "w"),
        ]:
            self._hist_tree.heading(col, text=heading)
            self._hist_tree.column(col, width=width, anchor=anchor)

        sb = ttk.Scrollbar(frame, orient="vertical", command=self._hist_tree.yview)
        self._hist_tree.configure(yscrollcommand=sb.set)
        self._hist_tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

    # ══════════════════════════════════════════════════════════════════
    # PAUTA DESAFÍO A — Buscar cliente por DNI
    # ══════════════════════════════════════════════════════════════════

    def _buscar_cliente(self):
        dni = self._dni_entry.get().strip()
        if not dni:
            self._fijar_cliente(None, "⚠️ Ingresá un DNI para buscar.")
            return

        cliente, err = ClienteService.search_by_dni(dni)

        if err:
            # No existe o error de conexión — advertencia sin romper la app
            self._cliente_seleccionado = None
            self._fijar_cliente(None, f"❌ {err}")
            return

        # Cliente encontrado — fijado visual (nombre, ID, mascota)
        self._cliente_seleccionado = cliente
        mascota  = cliente.get("mascota_nombre") or "sin mascota"
        especie  = cliente.get("mascota_especie") or ""
        estado   = cliente.get("estado", "ACTIVO")
        msg = (
            f"✅  ID: {cliente['id']}  |  {cliente['nombre']}\n"
            f"    Estado: {estado}  |  Mascota: {mascota} {especie}"
        )
        self._fijar_cliente(cliente, msg)

    def _fijar_cliente(self, cliente: Optional[Dict], msg: str):
        """Fija visualmente el cliente en pantalla (Pauta A)."""
        if cliente:
            bg = COLORS["highlight_ok"]
            fg = COLORS["status_ok"]
        else:
            bg = COLORS["highlight_err"]
            fg = COLORS["status_err"]
        self._cliente_panel.configure(bg=bg)
        self._lbl_cliente.configure(text=msg, bg=bg, fg=fg)

    # ══════════════════════════════════════════════════════════════════
    # PAUTA DESAFÍO B — Buscar servicio por nombre (LIKE)
    # ══════════════════════════════════════════════════════════════════

    def _buscar_servicio(self):
        nombre = self._srv_entry.get().strip()
        if not nombre:
            self._mostrar_srv_info(None, "⚠️ Ingresá un nombre para buscar.")
            return

        resultados, err = ServicioService.search_by_nombre(nombre)

        if err:
            self._servicio_seleccionado = None
            self._mostrar_srv_info(None, f"❌ {err}")
            self._result_frame.pack_forget()
            return

        if not resultados:
            self._servicio_seleccionado = None
            self._mostrar_srv_info(None, f"❌ No se encontraron servicios con '{nombre}'.")
            self._result_frame.pack_forget()
            return

        if len(resultados) == 1:
            # Un solo resultado → selección automática (Pauta B)
            self._result_frame.pack_forget()
            self._seleccionar_servicio(resultados[0])
        else:
            # Múltiples resultados → mostrar listbox para elegir (Pauta B)
            self._resultados_busqueda = resultados
            self._listbox_srv.delete(0, "end")
            for srv in resultados:
                self._listbox_srv.insert(
                    "end",
                    f"#{srv['id']}  {srv['nombre']}  —  ${srv['precio']:.2f}  |  Stock: {srv['stock']}"
                )
            self._result_frame.pack(fill="x", pady=(6, 0))
            self._mostrar_srv_info(
                None, f"Se encontraron {len(resultados)} resultados. Seleccioná uno de la lista."
            )

    def _on_resultado_select(self, event):
        """Callback al seleccionar un item del listbox de múltiples resultados."""
        selection = self._listbox_srv.curselection()
        if not selection:
            return
        idx = selection[0]
        srv = self._resultados_busqueda[idx]
        self._seleccionar_servicio(srv)
        self._result_frame.pack_forget()

    def _seleccionar_servicio(self, srv: Dict):
        """
        Fija el servicio seleccionado:
        - Muestra ID, precio unitario y stock en tiempo real (Pauta B).
        - Habilita el campo de cantidad (Pauta B).
        """
        self._servicio_seleccionado = srv
        self._lbl_srv_nombre.configure(
            text=f"✅  #{srv['id']}  {srv['nombre']}",
            bg=COLORS["highlight_info"], fg=COLORS["status_ok"]
        )
        self._lbl_srv_detalle.configure(
            text=f"Precio unitario: ${srv['precio']:.2f}  |  Stock disponible: {srv['stock']} unid.",
            bg=COLORS["highlight_info"], fg=COLORS["text_dark"]
        )
        self._srv_panel.configure(bg=COLORS["highlight_info"])

        # Habilitar cantidad y botón (Pauta B: solo después de seleccionar)
        self._qty_entry.configure(state="normal")
        self._btn_add.configure(state="normal")
        self._qty_entry.delete(0, "end")
        self._qty_entry.focus()

    def _mostrar_srv_info(self, srv: Optional[Dict], msg: str):
        bg = COLORS["highlight_err"] if srv is None else COLORS["highlight_info"]
        fg = COLORS["status_err"] if srv is None else COLORS["text_muted"]
        self._srv_panel.configure(bg=bg)
        self._lbl_srv_nombre.configure(text=msg, bg=bg, fg=fg)
        self._lbl_srv_detalle.configure(text="", bg=bg)
        # Deshabilitar cantidad y botón si no hay servicio
        self._qty_entry.configure(state="disabled")
        self._btn_add.configure(state="disabled")

    # ══════════════════════════════════════════════════════════════════
    # CARRITO
    # ══════════════════════════════════════════════════════════════════

    def _add_to_cart(self):
        if not self._servicio_seleccionado:
            return

        qty_str = self._qty_entry.get().strip()
        if not qty_str.isdigit() or int(qty_str) <= 0:
            messagebox.showwarning("Atención", "Ingresá una cantidad válida (entero mayor a 0).")
            return

        qty = int(qty_str)
        srv = self._servicio_seleccionado

        if qty > srv["stock"]:
            messagebox.showwarning(
                "Stock insuficiente",
                f"Stock disponible: {srv['stock']}. No podés agregar {qty} unidades."
            )
            return

        subtotal = srv["precio"] * qty
        self._cart_items.append({
            "servicio_id":    srv["id"],
            "nombre":         srv["nombre"],
            "cantidad":       qty,
            "precio_unitario": srv["precio"],
            "subtotal":       subtotal,
        })
        self._update_cart_display()

        # Resetear búsqueda de servicio
        self._srv_entry.delete(0, "end")
        self._qty_entry.delete(0, "end")
        self._qty_entry.configure(state="disabled")
        self._btn_add.configure(state="disabled")
        self._servicio_seleccionado = None
        self._mostrar_srv_info(None, "Sin servicio seleccionado.")

    def _update_cart_display(self):
        self._cart_text.configure(state="normal")
        self._cart_text.delete("1.0", "end")
        total = 0.0
        for item in self._cart_items:
            line = (
                f"{item['nombre']}  x{item['cantidad']}"
                f"  @  ${item['precio_unitario']:.2f}"
                f"  =  ${item['subtotal']:.2f}\n"
            )
            self._cart_text.insert("end", line)
            total += item["subtotal"]
        self._cart_text.configure(state="disabled")
        self._lbl_total.configure(text=f"Total: ${total:.2f}")

    def _clear_cart(self):
        self._cart_items.clear()
        self._update_cart_display()

    # ══════════════════════════════════════════════════════════════════
    # CONFIRMAR CONSULTA
    # ══════════════════════════════════════════════════════════════════

    def _confirm_consulta(self):
        if not self._cliente_seleccionado:
            messagebox.showwarning(
                "Cliente requerido",
                "Primero buscá y seleccioná un cliente por DNI (Paso 1)."
            )
            return

        if not self._cart_items:
            messagebox.showwarning(
                "Carrito vacío",
                "Agregá al menos un servicio al carrito antes de confirmar."
            )
            return

        observaciones  = self._obs_entry.get().strip()
        cliente_id     = self._cliente_seleccionado["id"]
        items_payload  = [
            {"servicio_id": i["servicio_id"], "cantidad": i["cantidad"]}
            for i in self._cart_items
        ]

        ok, err = ConsultaService.create(cliente_id, items_payload, observaciones)

        if not ok:
            messagebox.showerror("Error al registrar", err or "Error desconocido.")
            self._lbl_consulta_status.configure(
                text=f"Error: {err}", fg=COLORS["status_err"]
            )
            return

        messagebox.showinfo("Éxito", "✅ Consulta registrada exitosamente.")
        self._lbl_consulta_status.configure(
            text="Consulta registrada correctamente.", fg=COLORS["status_ok"]
        )

        # Resetear formulario
        self._cart_items.clear()
        self._update_cart_display()
        self._cliente_seleccionado = None
        self._fijar_cliente(None, "Sin cliente seleccionado.")
        self._dni_entry.delete(0, "end")
        self._obs_entry.delete(0, "end")

        self.load_history()

    # ══════════════════════════════════════════════════════════════════
    # HISTORIAL
    # ══════════════════════════════════════════════════════════════════

    def load_history(self):
        for item in self._hist_tree.get_children():
            self._hist_tree.delete(item)

        consultas, err = ConsultaService.get_all()
        if err or not consultas:
            return

        for c in consultas:
            items_str = "  |  ".join([
                f"{i['servicio_nombre']} x{i['cantidad']} (${i['subtotal']:.2f})"
                for i in c.get("items", [])
            ])
            self._hist_tree.insert("", "end", values=(
                c["id"],
                c["cliente_nombre"],
                c["fecha"],
                f"${c['total']:.2f}",
                items_str or "-",
            ))

    def refresh(self):
        """Sincroniza el historial al cambiar de pantalla."""
        self.load_history()

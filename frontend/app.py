import tkinter as tk

from frontend.config import WINDOW_TITLE, WINDOW_SIZE, MIN_WINDOW_SIZE, COLORS
from frontend.components.sidebar import AppSidebar
from frontend.views.cliente_view import ClienteView
from frontend.views.servicio_view import ServicioView
from frontend.views.consulta_view import ConsultaView


class MainWindow(tk.Tk):
    """Ventana principal — orquesta la barra lateral y la navegación entre vistas."""

    def __init__(self):
        super().__init__()
        self.title(WINDOW_TITLE)
        self.geometry(WINDOW_SIZE)
        self.minsize(*MIN_WINDOW_SIZE)
        self.configure(bg=COLORS["content_bg"])

        # Barra lateral fija
        self.sidebar = AppSidebar(self, on_navigate=self.show_view)
        self.sidebar.pack(side="left", fill="y")

        # Área de contenido
        self.content_area = tk.Frame(self, bg=COLORS["content_bg"])
        self.content_area.pack(side="left", fill="both", expand=True)

        # Instanciar todas las vistas (sin mostrarlas aún)
        self.views = {
            "clientes":  ClienteView(self.content_area),
            "servicios": ServicioView(self.content_area),
            "consultas": ConsultaView(self.content_area),
        }

        # Mostrar vista inicial
        self.show_view("clientes")

    def show_view(self, view_name: str):
        """
        Oculta todas las vistas con pack_forget y monta la seleccionada.
        Llama a refresh() para sincronizar datos al cambiar de pantalla.
        """
        for view in self.views.values():
            view.pack_forget()

        self.sidebar.set_active_button(view_name)
        selected_view = self.views.get(view_name)

        if selected_view:
            selected_view.pack(fill="both", expand=True)
            if hasattr(selected_view, "refresh"):
                selected_view.refresh()

import requests
from typing import List, Dict, Optional, Tuple

from frontend.config import API_BASE_URL


class ServicioService:
    BASE = f"{API_BASE_URL}/servicios"

    @staticmethod
    def get_all() -> Tuple[Optional[List[Dict]], Optional[str]]:
        try:
            res = requests.get(f"{ServicioService.BASE}/", timeout=5)
            if res.status_code == 200:
                return res.json(), None
            return None, f"Error {res.status_code}"
        except requests.exceptions.RequestException as e:
            return None, f"Fallo de conexión: {e}"

    @staticmethod
    def search_by_nombre(nombre: str) -> Tuple[Optional[List[Dict]], Optional[str]]:
        """Pauta Desafío B — búsqueda parcial LIKE %nombre%."""
        try:
            res = requests.get(
                f"{ServicioService.BASE}/search",
                params={"nombre": nombre},
                timeout=5
            )
            if res.status_code == 200:
                return res.json(), None
            return None, f"Error {res.status_code}"
        except requests.exceptions.RequestException as e:
            return None, f"Fallo de conexión: {e}"

    @staticmethod
    def create(
        nombre: str, descripcion: str, precio: float, stock: int
    ) -> Tuple[Optional[Dict], Optional[str]]:
        try:
            data = {
                "nombre": nombre, "descripcion": descripcion or None,
                "precio": precio, "stock": stock,
            }
            res = requests.post(f"{ServicioService.BASE}/", json=data, timeout=5)
            if res.status_code == 201:
                return res.json(), None
            return None, res.json().get("detail", f"Error {res.status_code}")
        except requests.exceptions.RequestException as e:
            return None, f"Fallo de conexión: {e}"

    @staticmethod
    def update(
        servicio_id: int, nombre: str, descripcion: str, precio: float, stock: int
    ) -> Tuple[Optional[Dict], Optional[str]]:
        try:
            data = {
                "nombre": nombre, "descripcion": descripcion or None,
                "precio": precio, "stock": stock,
            }
            res = requests.put(f"{ServicioService.BASE}/{servicio_id}", json=data, timeout=5)
            if res.status_code == 200:
                return res.json(), None
            return None, res.json().get("detail", f"Error {res.status_code}")
        except requests.exceptions.RequestException as e:
            return None, f"Fallo de conexión: {e}"

    @staticmethod
    def delete(servicio_id: int) -> Tuple[bool, Optional[str]]:
        try:
            res = requests.delete(f"{ServicioService.BASE}/{servicio_id}", timeout=5)
            if res.status_code == 200:
                return True, None
            return False, res.json().get("detail", f"Error {res.status_code}")
        except requests.exceptions.RequestException as e:
            return False, f"Fallo de conexión: {e}"

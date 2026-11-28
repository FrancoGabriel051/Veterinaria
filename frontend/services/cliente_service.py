import requests
from typing import List, Dict, Optional, Tuple

from frontend.config import API_BASE_URL


class ClienteService:
    BASE = f"{API_BASE_URL}/clientes"

    @staticmethod
    def get_all() -> Tuple[Optional[List[Dict]], Optional[str]]:
        try:
            res = requests.get(f"{ClienteService.BASE}/", timeout=5)
            if res.status_code == 200:
                return res.json(), None
            return None, f"Error {res.status_code}: No se pudo obtener la lista"
        except requests.exceptions.RequestException as e:
            return None, f"Fallo de conexión con la API: {e}"

    @staticmethod
    def search_by_dni(dni: str) -> Tuple[Optional[Dict], Optional[str]]:
        """Pauta Desafío A."""
        try:
            res = requests.get(f"{ClienteService.BASE}/search", params={"dni": dni}, timeout=5)
            if res.status_code == 200:
                return res.json(), None
            if res.status_code == 404:
                return None, res.json().get("detail", f"No se encontró cliente con DNI {dni}")
            return None, f"Error {res.status_code}"
        except requests.exceptions.RequestException as e:
            return None, f"Fallo de conexión: {e}"

    @staticmethod
    def create(
        nombre: str, dni: str, telefono: str,
        email: str, mascota_nombre: str, mascota_especie: str,
        estado: str = "ACTIVO"
    ) -> Tuple[Optional[Dict], Optional[str]]:
        try:
            data = {
                "nombre": nombre, "dni": dni,
                "telefono": telefono or None, "email": email or None,
                "mascota_nombre": mascota_nombre or None,
                "mascota_especie": mascota_especie or None,
                "estado": estado,
            }
            res = requests.post(f"{ClienteService.BASE}/", json=data, timeout=5)
            if res.status_code == 201:
                return res.json(), None
            return None, res.json().get("detail", f"Error {res.status_code}")
        except requests.exceptions.RequestException as e:
            return None, f"Fallo de conexión: {e}"

    @staticmethod
    def update(
        cliente_id: int, nombre: str, dni: str, telefono: str,
        email: str, mascota_nombre: str, mascota_especie: str,
        estado: str = "ACTIVO"
    ) -> Tuple[Optional[Dict], Optional[str]]:
        try:
            data = {
                "nombre": nombre, "dni": dni,
                "telefono": telefono or None, "email": email or None,
                "mascota_nombre": mascota_nombre or None,
                "mascota_especie": mascota_especie or None,
                "estado": estado,
            }
            res = requests.put(f"{ClienteService.BASE}/{cliente_id}", json=data, timeout=5)
            if res.status_code == 200:
                return res.json(), None
            return None, res.json().get("detail", f"Error {res.status_code}")
        except requests.exceptions.RequestException as e:
            return None, f"Fallo de conexión: {e}"

    @staticmethod
    def delete(cliente_id: int) -> Tuple[bool, Optional[str]]:
        try:
            res = requests.delete(f"{ClienteService.BASE}/{cliente_id}", timeout=5)
            if res.status_code == 200:
                return True, None
            return False, res.json().get("detail", f"Error {res.status_code}")
        except requests.exceptions.RequestException as e:
            return False, f"Fallo de conexión: {e}"

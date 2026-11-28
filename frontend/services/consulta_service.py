import requests
from typing import List, Dict, Optional, Tuple

from frontend.config import API_BASE_URL


class ConsultaService:
    BASE = f"{API_BASE_URL}/consultas"

    @staticmethod
    def get_all() -> Tuple[Optional[List[Dict]], Optional[str]]:
        try:
            res = requests.get(f"{ConsultaService.BASE}/", timeout=5)
            if res.status_code == 200:
                return res.json(), None
            return None, f"Error {res.status_code}"
        except requests.exceptions.RequestException as e:
            return None, f"Fallo de conexión: {e}"

    @staticmethod
    def create(
        cliente_id: int,
        items: List[Dict],
        observaciones: str = "",
    ) -> Tuple[Optional[Dict], Optional[str]]:
        try:
            data = {
                "cliente_id": cliente_id,
                "items": items,
                "observaciones": observaciones,
            }
            res = requests.post(f"{ConsultaService.BASE}/", json=data, timeout=5)
            if res.status_code == 201:
                return res.json(), None
            return None, res.json().get("detail", f"Error {res.status_code}")
        except requests.exceptions.RequestException as e:
            return None, f"Fallo de conexión: {e}"

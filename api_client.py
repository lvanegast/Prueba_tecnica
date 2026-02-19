import requests
import time

APIS = [
    {"url": "https://open.er-api.com/v6/latest/USD", "nombre": "API primaria"},
    {"url": "https://v6.exchangerate-api.com/v6/latest/USD", "nombre": "API fallback"},
]
MAX_RETRIES = 3


def get_exchange_rate():
    """Obtiene el tipo de cambio USD/COP con reintentos y fallback."""
    for api in APIS:
        for attempt in range(MAX_RETRIES):
            try:
                response = requests.get(api["url"], timeout=10)
                response.raise_for_status()
                rate = response.json()["rates"]["COP"]
                print(f"Tipo de cambio USD/COP obtenido desde {api['nombre']}: {rate}")
                return rate
            except Exception as e:
                print(f"[{api['nombre']}] Intento {attempt + 1}/{MAX_RETRIES} fallido: {e}")
                if attempt < MAX_RETRIES - 1:
                    time.sleep(2)
        print(f"\n{api['nombre']} no disponible. Intentando siguiente...")

    print("ERROR: Todas las APIs fallaron. No se pudo obtener el tipo de cambio.")
    raise SystemExit(1)


import os
import json
from urllib import response
import requests
from pathlib import Path
from dotenv import load_dotenv

# Ścieżka do folderu projektu
BASE_DIR = Path(__file__).resolve().parent

# Wczytanie klucza API z .env
load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("WG_API_KEY")
BASE_URL = "https://api.windguru.cz/v1"

# Współrzędne Monte Fitz Roy
LAT = -49.2712
LON = -73.0432

SUMMIT_ALTITUDE = 3405

# Modele do sprawdzenia
MODELS = ["ifs", "gfs", "icon"]


def get_forecast():
    if not API_KEY:
        raise ValueError("Brak WG_API_KEY w pliku .env")

    url = f"{BASE_URL}/forecast/point"

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Accept": "application/json"
    }

    params = {
        "lat": LAT,
        "lon": LON,
        "models": ",".join(MODELS),
        "level": 700  # Przykładowy poziom 700 hPa (~3000 m n.p.m.)
    }

    print("POBIERANIE PROGNOZY – MONTE FITZ ROY")
    print(f"Współrzędne: {LAT}, {LON}")
    print(f"Modele: {', '.join(MODELS)}")

    response = requests.get(
        url,
        headers=headers,
        params=params,
        timeout=30
    )

    print("HTTP status:", response.status_code)

    if not response.ok:
        print("\nBŁĄD Z API WINDGURU:")
        print(response.text)
        return

    data = response.json()

    output_file = BASE_DIR / "forecast.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)

    print("\nOdpowiedź API:")
    print(json.dumps(data, indent=2, ensure_ascii=False)[:10000])

    print(f"\nZapisano dane w: {output_file}")


if __name__ == "__main__":
    get_forecast()

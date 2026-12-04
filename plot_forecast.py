from datetime import datetime
import json
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

# Wczytanie pliku JSON
BASE_DIR = Path(__file__).resolve().parent
with open(BASE_DIR / "forecast.json", "r", encoding="utf-8") as f:
  data = json.load(f)

fig, axes = plt.subplots(3, 1, figsize=(14, 10), sharex=True)
colors = {"ifs": "blue", "gfs": "orange", "icon": "green"}

for forecast in data["forecasts"]:
  model_key = forecast["model"]
  model_name = forecast["model_name"]

  # Tworzenie DataFrame dla każdego modelu i ustawienie czasu jako indeksu
  df = pd.DataFrame({
      "time": pd.to_datetime(forecast["time"]),
      "wind_spd": forecast.get("WINDSPD", [None] * len(forecast["time"])),
      "gust": forecast.get("GUST", [None] * len(forecast["time"])),
      "tmp": forecast.get("TMP", [None] * len(forecast["time"])),
      "tcdc": forecast.get("TCDC", [None] * len(forecast["time"])),
  })
  df.set_index("time", inplace=True)

  # Wykres 1: Wiatr i porywy
  axes[0].plot(
      df.index,
      df["gust"],
      label=f"{model_name} - Porywy (kt)",
      color=colors.get(model_key, "black"),
      linestyle="--",
      alpha=0.7,
  )
  axes[0].plot(
      df.index,
      df["wind_spd"],
      label=f"{model_name} - Wiatr (kt)",
      color=colors.get(model_key, "black"),
      linestyle="-",
  )

  # Wykres 2: Temperatura
  axes[1].plot(
      df.index,
      df["tmp"],
      label=f"{model_name} - Temp (°C)",
      color=colors.get(model_key, "black"),
  )

  # Wykres 3: Zachmurzenie
  axes[2].plot(
      df.index,
      df["tcdc"],
      label=f"{model_name} - Zachmurzenie (%)",
      color=colors.get(model_key, "black"),
  )

# Konfiguracja osi i limitów bezpieczeństwa
axes[0].set_title(
    "Monte Fitz Roy – Porównanie modeli pogodowych (Wyrównane czasowo)"
)
axes[0].set_ylabel("Prędkość [kt]")
axes[0].legend(loc="upper left", fontsize=8)
axes[0].grid(True)
axes[0].axhline(
    y=35, color="red", linestyle=":", label="Limit porywów (35 kt)"
)

axes[1].set_ylabel("Temperatura [°C]")
axes[1].legend(loc="upper left", fontsize=8)
axes[1].grid(True)
axes[1].axhline(y=0, color="gray", linestyle="--")

axes[2].set_ylabel("Zachmurzenie [%]")
axes[2].set_xlabel("Czas")
axes[2].legend(loc="upper left", fontsize=8)
axes[2].grid(True)

# Automatyczne formatowanie dat na osi X, żeby się nie nakładały
fig.autofmt_xdate()
plt.tight_layout()
plt.show()
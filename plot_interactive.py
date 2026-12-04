import json
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Wczytanie danych
BASE_DIR = Path(__file__).resolve().parent
with open(BASE_DIR / "forecast.json", "r", encoding="utf-8") as f:
  data = json.load(f)

# Tworzenie 4 połączonych wykresów (Wiatr, Temperatura, Zachmurzenie, Opady)
fig = make_subplots(
    rows=4,
    cols=1,
    shared_xaxes=True,
    vertical_spacing=0.05,
    subplot_titles=(
        "Prędkość wiatru i porywy [km/h]",
        "Temperatura [°C]",
        "Zachmurzenie całkowite [%]",
        "Opady [mm] (słupki)",
    ),
)

colors = {"ifs": "#1f77b4", "gfs": "#ff7f0e", "icon": "#2ca02c"}
KT_TO_KMH = 1.852

for forecast in data["forecasts"]:
  model_key = forecast["model"]
  model_name = forecast["model_name"]
  color = colors.get(model_key, "black")
  n = len(forecast["time"])

  # Pobieranie surowych tablic opadów (z zabezpieczeniem przed brakiem klucza)
  apcp1 = pd.Series(forecast.get("APCP1", [None] * n), dtype="float64")
  apcp = pd.Series(forecast.get("APCP", [None] * n), dtype="float64")
  apcp6 = pd.Series(forecast.get("APCP6", [None] * n), dtype="float64")

  # Łączenie dostępnych danych opadowych w jedną ciągłą serię
  precip_combined = apcp1.combine_first(apcp).combine_first(apcp6).fillna(0)

  df = pd.DataFrame({
      "time": pd.to_datetime(forecast["time"]),
      "wind_kmh": [
          round(x * KT_TO_KMH, 1) if x is not None else None
          for x in forecast.get("WINDSPD", [])
      ],
      "gust_kmh": [
          round(x * KT_TO_KMH, 1) if x is not None else None
          for x in forecast.get("GUST", [])
      ],
      "tmp": forecast.get("TMP", []),
      "tcdc": forecast.get("TCDC", []),
      "precip": precip_combined,
  })

  # 1. Wiatr i porywy (km/h)
  fig.add_trace(
      go.Scatter(
          x=df["time"],
          y=df["gust_kmh"],
          name=f"{model_name} (Porywy)",
          line=dict(color=color, dash="dash", width=1.5),
          legendgroup=model_key,
      ),
      row=1,
      col=1,
  )

  fig.add_trace(
      go.Scatter(
          x=df["time"],
          y=df["wind_kmh"],
          name=f"{model_name} (Wiatr)",
          line=dict(color=color, width=2.5),
          legendgroup=model_key,
      ),
      row=1,
      col=1,
  )

  # 2. Temperatura
  fig.add_trace(
      go.Scatter(
          x=df["time"],
          y=df["tmp"],
          name=f"{model_name} (Temp)",
          line=dict(color=color, width=2),
          legendgroup=model_key,
          showlegend=False,
      ),
      row=2,
      col=1,
  )

  # 3. Zachmurzenie
  fig.add_trace(
      go.Scatter(
          x=df["time"],
          y=df["tcdc"],
          name=f"{model_name} (Chmury)",
          line=dict(color=color, width=2),
          legendgroup=model_key,
          showlegend=False,
      ),
      row=3,
      col=1,
  )

  # 4. Opady (wykres słupkowy)
  fig.add_trace(
      go.Bar(
          x=df["time"],
          y=df["precip"],
          name=f"{model_name} (Opady)",
          marker_color=color,
          opacity=0.65,
          legendgroup=model_key,
          showlegend=False,
      ),
      row=4,
      col=1,
  )

# Linie odniesienia
fig.add_hline(
    y=65,
    line_dash="dot",
    line_color="red",
    annotation_text="Limit bezpieczeństwa (~65 km/h)",
    row=1,
    col=1,
)
fig.add_hline(y=0, line_dash="dash", line_color="gray", row=2, col=1)

# Konfiguracja układu, suwaka i grupowania słupków
fig.update_layout(
    title="Monte Fitz Roy – Interaktywna analiza modeli pogodowych",
    height=1000,
    barmode="group",  # Słupki opadów dla modeli obok siebie, zamiast na sobie
    hovermode="x unified",
    xaxis4=dict(
        dtick=3600000 * 6,
        tickformat="%d.%m %H:%M",
        rangeslider=dict(visible=True, thickness=0.03),
    ),
)

fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor="LightGray")
fig.write_html("index.html")
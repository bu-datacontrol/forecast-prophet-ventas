"""Genera index.html (raíz del repo) desde dashboard/datos_modelo.json.

datos_modelo.json lo exporta la sección 12 del notebook. Uso, desde la raíz del repo:

    python dashboard/build_dashboard.py
"""
import json
from pathlib import Path

from scipy import stats

RAIZ = Path(__file__).resolve().parent.parent
D = json.loads((RAIZ / "dashboard/datos_modelo.json").read_text(encoding="utf-8"))

# Controles: el tablero calcula escenarios y probabilidades con la normal(yhat, yhat·rmse_rel), igual que el notebook
z = stats.norm.ppf(0.90)
for f in D["fc_mensual"]:
    sd = f["yhat"] * D["rmse_rel"]
    p10, p50, p90 = D["control"]["escenarios"][f["mes"]]
    assert abs(round(f["yhat"] - z * sd) - p10) <= 1 and abs(round(f["yhat"]) - p50) <= 1 and abs(round(f["yhat"] + z * sd) - p90) <= 1
obj = next(f for f in D["fc_mensual"] if f["mes"] == D["mes_objetivo"])
assert abs(obj["yhat"] - D["control"]["mu"]) < 1e-6
assert abs(stats.norm.ppf(0.20, obj["yhat"], obj["yhat"] * D["rmse_rel"]) - D["control"]["meta_80"]) < 1e-6
assert all(f["dias"] == f["dias_mes"] for f in D["fc_mensual"]), "hay meses proyectados incompletos"

D["nota"] = ("Datos sintéticos · Prophet aditivo con feriados de Chile · la incertidumbre mensual es una normal con desviación = "
             "forecast × error relativo del backtesting (" + f"{D['rmse_rel'] * 100:.2f}".replace(".", ",") + " %), la misma fórmula del notebook · código en "
             '<a href="https://github.com/bu-datacontrol/forecast-prophet-ventas">github.com/bu-datacontrol/forecast-prophet-ventas</a>.')
html = (RAIZ / "dashboard/plantilla.html").read_text(encoding="utf-8")
assert "/*__DATA__*/null" in html
html = html.replace("/*__DATA__*/null", json.dumps(D, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))
(RAIZ / "index.html").write_text(html, encoding="utf-8")
print(f"index.html generado ({len(html) / 1024:.0f} KB) · escenarios P10/P50/P90 y meta 80 % verificados contra el notebook")

# =============================================================================
# Indicadores departamentales 2022–2025 para el mapa de la aplicación
#
# Uso: en Google Colab, ejecute primero el script completo del proyecto (colab_geih_completo.py, en la
# carpeta del repositorio de Drive). Ese script deja en memoria la base analítica `d` y la función
# `niveles`, con el mismo protocolo auditado del artículo. Después pegue y ejecute esta celda.
#
# Salida: indicadores_departamentales_2022_2025.csv (en la carpeta de resultados y descargado al navegador).
# Copie el archivo a data/departamental/ del repositorio: la app lo detecta y habilita el selector de año.
# =============================================================================
import os

import pandas as pd

try:
    d, niveles  # noqa: B018  (deben existir tras ejecutar colab_geih_completo.py)
except NameError as e:
    raise SystemExit("Ejecute primero colab_geih_completo.py en este mismo cuaderno.") from e

NOMBRES = {5: "Antioquia", 8: "Atlántico", 11: "Bogotá, D.C.", 13: "Bolívar", 15: "Boyacá", 17: "Caldas", 18: "Caquetá",
           19: "Cauca", 20: "Cesar", 23: "Córdoba", 25: "Cundinamarca", 27: "Chocó", 41: "Huila", 44: "La Guajira",
           47: "Magdalena", 50: "Meta", 52: "Nariño", 54: "Norte de Santander", 63: "Quindío", 66: "Risaralda",
           68: "Santander", 70: "Sucre", 73: "Tolima", 76: "Valle del Cauca", 81: "Arauca", 85: "Casanare",
           86: "Putumayo", 88: "San Andrés, Providencia y Santa Catalina", 91: "Amazonas", 94: "Guainía",
           95: "Guaviare", 97: "Vaupés", 99: "Vichada"}
SIN_PUBLICACION_ANUAL = {81, 85, 86, 88, 91, 94, 95, 97, 99}   # sin resultados departamentales anuales del DANE

filas = []
for (anio, dpto), g in d[d["ANIO"].between(2022, 2025)].groupby(["ANIO", "DPTO"]):
    dpto = int(dpto)
    a, e = niveles(g, "FTP_A"), niveles(g, "FTP_E")
    pet = g["PET"] == 1
    filas.append({
        "cod_dane": f"{dpto:02d}", "departamento": NOMBRES.get(dpto, str(dpto)), "anio": int(anio),
        **{k: round(a[k], 4) for k in ["TGP", "TO", "LU1", "LU2", "LU3", "LU4", "Latencia"]},
        "pct_SIH": round(100 * a["SIH"] / a["sub_total"], 4), "PET": round(a["PET"], 4), "subutilizados": round(a["sub_total"], 4),
        "n_pet": int(pet.sum()), "n_subutilizados": int(a["n_muestral"]), "LU4_estricta": round(e["LU4"], 4),
        "publicacion_anual_dane": dpto not in SIN_PUBLICACION_ANUAL,
    })
dep = pd.DataFrame(filas).sort_values(["anio", "cod_dane"])

# Control: Nariño y el total deben coincidir con la Tabla 4 del artículo (tolerancia de redondeo).
TABLA4_LU4 = {2022: 25.37, 2023: 24.70, 2024: 27.02, 2025: 23.43}
for anio, v in TABLA4_LU4.items():
    x = dep[(dep["anio"] == anio) & (dep["cod_dane"] == "52")]
    assert len(x) and abs(float(x["LU4"].iloc[0]) - v) <= 0.01, f"Nariño {anio}: LU4 no coincide con la Tabla 4"

ruta = os.path.join(R if "R" in globals() else ".", "indicadores_departamentales_2022_2025.csv")
dep.to_csv(ruta, index=False)
print(f"Listo: {ruta} · {len(dep)} filas")
try:
    from google.colab import files
    files.download(ruta)
except Exception:
    pass

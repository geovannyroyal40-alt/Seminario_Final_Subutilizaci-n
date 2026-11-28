"""Auditoría automática de la aplicación.

Uso (desde la raíz del repositorio, con las dependencias instaladas):
    python scripts/auditoria.py

Verifica, sin intervención manual:
  1. Datos        archivos, columnas, valores faltantes y códigos departamentales.
  2. Artículo     cada cifra que muestra la app frente al valor publicado en el artículo (Tablas 4–7 y texto).
  3. Identidades  jerarquía LU1 ≤ LU2, LU3 ≤ LU4; composición que suma 100; partición de Oaxaca-Blinder.
  4. Departamental Nariño 2022 en el mapa frente a la Tabla 4.
  5. Simulador    cotas, monotonicidad, inversión acotada y propiedades de la trayectoria impulso-respuesta.
  6. Asistente    fichas de datos, respuestas esperadas, seguimiento, rechazo fuera del artículo y exactitud en
                  los conjuntos de evaluación (scripts/evaluar_asistente.py).
  7. Mapa         lectura de cuatro formatos de geometría, 33 departamentos, modos de comparación, puestos y colores.
  8. Diseño       contraste de color WCAG 2.1 (texto ≥ 4,5:1).
  9. Páginas      ejecución completa de las ocho páginas con un Streamlit simulado (detecta errores de código).
 10. Código       compilación, importaciones sin uso, marcadores pendientes y estructura de las páginas.

Salidas: data/auditoria/auditoria.json (lo lee la página de Metodología) y AUDITORIA.md.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
os.chdir(RAIZ)

from src import asistente, datos, estilos, hallazgos, mapas, simulador  # noqa: E402

R: list[dict] = []


def chk(grupo: str, nombre: str, ok, obtenido="", esperado="") -> None:
    estado = "Pendiente" if ok is None else ("Superada" if ok else "Fallida")
    R.append({"grupo": grupo, "verificacion": nombre, "obtenido": str(obtenido), "esperado": str(esperado),
              "ok": bool(ok) if ok is not None else None, "estado": estado})


def cerca(grupo: str, nombre: str, obtenido: float, esperado: float, tol: float) -> None:
    chk(grupo, nombre, abs(obtenido - esperado) <= tol, round(obtenido, 4), f"{esperado} ± {tol}")


# 1. Datos -----------------------------------------------------------------------------------------
ind, zs, dis, ob, val = datos.indicadores(), datos.zona_sexo(), datos.disimilitud(), datos.oaxaca(), datos.validacion()
dep, corpus = datos.departamental(), datos.corpus()
for nombre, df, cols in [("indicadores", ind, ["territorio", "anio", "TGP", "TO", "LU1", "LU2", "LU3", "LU4", "Latencia", "pct_D", "pct_SIH", "pct_FTP"]),
                         ("zona y sexo", zs, ["categoria", "territorio", "TGP", "TO", "LU1", "LU4", "Latencia"]),
                         ("disimilitud", dis, ["poblacion", "variable", "D"]),
                         ("Oaxaca-Blinder", ob, ["modelo", "especificacion", "componente", "valor_pp", "ee_pp"]),
                         ("validación DANE", val, ["territorio", "anio", "valor_articulo", "valor_dane"]),
                         ("departamental", dep, ["cod_dane", "departamento", "anio", "LU1", "LU4", "Latencia", "publicacion_anual_dane"])]:
    faltan = [c for c in cols if c not in df.columns]
    chk("Datos", f"Columnas de {nombre}", not faltan, ", ".join(faltan) or "completas", "completas")
    chk("Datos", f"Sin vacíos en columnas clave de {nombre}", not df[[c for c in cols if c in df.columns]].isna().any().any(),
        int(df[[c for c in cols if c in df.columns]].isna().sum().sum()), 0)
chk("Datos", "Indicadores: 2 territorios × 5 años", len(ind) == 10, len(ind), 10)
chk("Datos", "Oaxaca-Blinder: 2 modelos × 2 especificaciones", ob.groupby(["modelo", "especificacion"]).ngroups == 4,
    ob.groupby(["modelo", "especificacion"]).ngroups, 4)
d22 = dep[dep["anio"] == 2022]
chk("Datos", "Departamental 2022: 33 entidades", len(d22) == 33, len(d22), 33)
chk("Datos", "Códigos DANE únicos de dos dígitos", d22["cod_dane"].str.fullmatch(r"\d{2}").all() and d22["cod_dane"].is_unique, "", "")
chk("Datos", "24 entidades con publicación anual del DANE", int(d22["publicacion_anual_dane"].sum()) == 24,
    int(d22["publicacion_anual_dane"].sum()), 24)
chk("Datos", "Corpus del asistente en dos idiomas", {p["lang"] for p in corpus} == {"es", "en"} and len(corpus) > 200, len(corpus), "> 200")

# 2. Concordancia con el artículo -----------------------------------------------------------------
H = hallazgos.calcular(ind, zs, ob, val)
TABLA4 = {("Nariño", 2021): (69.92, 64.17, 8.22, 18.00, 16.50, 25.40, 70.57), ("Nariño", 2022): (74.84, 70.24, 6.14, 19.63, 12.85, 25.37, 77.51),
          ("Nariño", 2023): (76.43, 71.05, 7.05, 19.40, 13.17, 24.70, 73.34), ("Nariño", 2024): (75.70, 70.78, 6.50, 21.56, 13.00, 27.02, 77.63),
          ("Nariño", 2025): (74.09, 69.62, 6.03, 18.34, 11.89, 23.43, 75.87), ("Colombia", 2021): (64.78, 55.86, 13.76, 20.82, 21.37, 27.81, 54.88),
          ("Colombia", 2022): (63.63, 56.50, 11.21, 17.30, 16.84, 22.54, 53.42), ("Colombia", 2023): (64.14, 57.62, 10.16, 15.97, 15.87, 21.31, 55.37),
          ("Colombia", 2024): (63.91, 57.42, 10.16, 15.86, 15.32, 20.69, 53.72), ("Colombia", 2025): (64.30, 58.58, 8.89, 14.41, 13.94, 19.15, 56.14)}
for (ter, a), vals in TABLA4.items():
    for k, v in zip(["TGP", "TO", "LU1", "LU2", "LU3", "LU4", "Latencia"], vals):
        cerca("Artículo", f"Tabla 4 · {ter} {a} · {k}", datos.valor(ind, ter, a, k), v, 0.005)
TEXTO = [  # (nombre, valor en la app, valor publicado en el artículo, tolerancia de redondeo)
    ("LU4 estricta Nariño 2025 (7.4)", H["N_LU4_est"], 18.5, 0.05), ("LU4 estricta Colombia 2025 (7.4)", H["C_LU4_est"], 14.6, 0.05),
    ("Latencia estricta Nariño 2025 (7.4)", H["N_Lat_est"], 67, 0.5), ("Latencia estricta Colombia 2025 (7.4)", H["C_Lat_est"], 39, 0.5),
    ("Latencia Nariño 2022–2025, mínimo (7.3)", H["lat_N"][0], 73, 0.5), ("Latencia Nariño 2022–2025, máximo (7.3)", H["lat_N"][1], 78, 0.5),
    ("Latencia Colombia 2022–2025, mínimo (7.3)", H["lat_C"][0], 53, 0.5), ("Latencia Colombia 2022–2025, máximo (7.3)", H["lat_C"][1], 56, 0.5),
    ("Razón L/(1−L) Nariño, mínimo (7.3)", H["razon_N"][0], 2.75, 0.005), ("Razón L/(1−L) Nariño, máximo (7.3)", H["razon_N"][1], 3.47, 0.005),
    ("Razón L/(1−L) Colombia, mínimo (7.3)", H["razon_C"][0], 1.15, 0.005), ("Razón L/(1−L) Colombia, máximo (7.3)", H["razon_C"][1], 1.28, 0.005),
    ("Brecha LU1 de menor magnitud (7.3)", H["brecha_LU1"][1], -2.86, 0.005), ("Brecha LU1 de mayor magnitud (7.3)", H["brecha_LU1"][0], -5.54, 0.005),
    ("Brecha LU4 mínima desde 2022 (7.3)", H["brecha_LU4_desde2022"][0], 2.83, 0.005), ("Brecha LU4 máxima (7.3)", H["brecha_LU4_desde2022"][1], 6.33, 0.005),
    ("Año de la brecha LU4 máxima (7.3)", H["brecha_LU4_max_anio"], 2024, 0),
    ("Composición Colombia D, mínimo (7.5)", H["comp_C_D"][0], 44, 0.5), ("Composición Colombia D, máximo (7.5)", H["comp_C_D"][1], 47, 0.5),
    ("Composición Colombia SIH, mínimo (7.5)", H["comp_C_SIH"][0], 25, 0.5), ("Composición Colombia SIH, máximo (7.5)", H["comp_C_SIH"][1], 27, 0.5),
    ("Composición Nariño SIH, mínimo (7.5)", H["comp_N_SIH"][0], 47, 0.5), ("Composición Nariño SIH, máximo (7.5)", H["comp_N_SIH"][1], 52, 0.5),
    ("Composición Nariño D, mínimo (7.5)", H["comp_N_D"][0], 22, 0.5), ("Composición Nariño D, máximo (7.5)", H["comp_N_D"][1], 27, 0.5),
    ("Composición FTP, mínimo (7.5)", H["comp_FTP"][0], 26, 0.5), ("Composición FTP, máximo (7.5)", H["comp_FTP"][1], 30, 0.5),
    ("Subutilizados Nariño 2025 (7.2)", H["N_sub"], 241864, 1), ("PET Nariño 2025 (7.2)", H["N_PET"], 1306384, 1),
    ("Tabla 6 · rural Nariño LU1", H["rur_N_LU1"], 3.3, 0.05), ("Tabla 6 · rural Colombia LU1", H["rur_C_LU1"], 7.4, 0.05),
    ("Tabla 6 · rural Nariño LU4", H["rur_N_LU4"], 23.2, 0.05), ("Tabla 6 · rural Nariño latencia", H["rur_N_Latencia"], 86.6, 0.05),
    ("Tabla 6 · cabecera Nariño latencia", H["cab_N_Latencia"], 64.4, 0.05), ("Tabla 6 · cabecera Nariño LU1", H["cab_N_LU1"], 10.6, 0.05),
    ("Tabla 6 · hombres Nariño TGP", H["hom_N_TGP"], 85.3, 0.05), ("Tabla 6 · hombres Nariño LU4", H["hom_N_LU4"], 18.3, 0.05),
    ("Tabla 6 · mujeres Nariño TGP", H["muj_N_TGP"], 66.0, 0.05), ("Tabla 6 · mujeres Nariño LU4", H["muj_N_LU4"], 32.5, 0.05),
    ("Mujeres − hombres LU4 Nariño (7.6)", H["muj_menos_hom_LU4_N"], 14.2, 0.05), ("Mujeres Nariño − Colombia LU4 (7.6)", H["muj_N_menos_C_LU4"], 4.8, 0.05),
    ("Tabla 7 · A media Nariño", H["obA_logit_N"], 25.14, 0.005), ("Tabla 7 · A media resto", H["obA_logit_R"], 20.74, 0.005),
    ("Tabla 7 · A diferencia", H["obA_logit_dif"], 4.40, 0.005), ("Tabla 7 · A explicado", H["obA_logit_exp"], 1.69, 0.005),
    ("Tabla 7 · A explicado (%)", H["obA_logit_exp_pct"], 38.3, 0.05), ("Tabla 7 · A no explicado", H["obA_logit_noexp"], 2.72, 0.005),
    ("Tabla 7 · A escolaridad", H["obA_ESCOLARIDAD"], 0.86, 0.005), ("Tabla 7 · A sexo", H["obA_SEXO"], 0.50, 0.005),
    ("Tabla 7 · A edad", H["obA_EDAD_GRUPO"], 0.23, 0.005), ("Tabla 7 · A zona", H["obA_ZONA"], 0.07, 0.005),
    ("Tabla 7 · B media Nariño", H["obB_logit_N"], 14.22, 0.005), ("Tabla 7 · B media resto", H["obB_logit_R"], 6.10, 0.005),
    ("Tabla 7 · B diferencia", H["obB_logit_dif"], 8.12, 0.005), ("Tabla 7 · B explicado", H["obB_logit_exp"], 2.26, 0.005),
    ("Tabla 7 · B explicado (%)", H["obB_logit_exp_pct"], 27.8, 0.05), ("Tabla 7 · B no explicado", H["obB_logit_noexp"], 5.86, 0.005),
    ("Tabla 7 · B informalidad", H["obB_INFORMAL"], 1.87, 0.005), ("Tabla 7 · B posición", H["obB_POSICION"], 0.62, 0.005),
    ("Tabla 7 · B rama", H["obB_RAMA"], -0.20, 0.005), ("Tabla 7 · B escolaridad", H["obB_ESCOLARIDAD"], -0.23, 0.005),
    ("Tabla 7 · A lineal explicado (%)", H["obA_MLP_exp_pct"], 37.1, 0.05), ("Tabla 7 · B lineal explicado (%)", H["obB_MLP_exp_pct"], 28.9, 0.05),
    ("Tabla 7 · A lineal explicado (pp)", H["obA_MLP_exp"], 1.63, 0.005), ("Tabla 7 · B lineal explicado (pp)", H["obB_MLP_exp"], 2.35, 0.005),
    ("Validación DANE · desviación máxima de LU1 (7.1)", H["dane_desv_max"], 0.15, 0.005),
]
for nombre, v, e, tol in TEXTO:
    cerca("Artículo", nombre, float(v), e, tol)
oc = dis[dis["poblacion"] == "Ocupados"].set_index("variable")["D"]
for var, e in {"Sexo": .03, "Edad": .06, "Escolaridad": .21, "Rama de actividad": .28, "Informalidad (pensión)": .26, "Posición ocupacional": .23}.items():
    cerca("Artículo", f"Figura 3b · ocupados · {var}", float(oc[var]), e, 0.001)

# 3. Identidades ----------------------------------------------------------------------------------
for _, r in ind.iterrows():
    chk("Identidades", f"Jerarquía LU · {r['territorio']} {r['anio']}", r["LU1"] <= r["LU2"] <= r["LU4"] and r["LU1"] <= r["LU3"] <= r["LU4"])
    cerca("Identidades", f"Composición suma 100 · {r['territorio']} {r['anio']}", r["pct_D"] + r["pct_SIH"] + r["pct_FTP"], 100, 0.05)
    cerca("Identidades", f"Participación de D = 100 − latencia · {r['territorio']} {r['anio']}", r["pct_D"], 100 - r["Latencia"], 0.02)
t = ob.set_index(["modelo", "especificacion", "componente"])["valor_pp"]
for m in ("A", "B"):
    for esp in ("logit", "MLP"):
        cerca("Identidades", f"Explicado + no explicado = diferencia · {m} {esp}", t[(m, esp, "explicado")] + t[(m, esp, "no_explicado")], t[(m, esp, "diferencia")], 0.01)
        cerca("Identidades", f"Diferencia = media Nariño − media resto · {m} {esp}", t[(m, esp, "media_N")] - t[(m, esp, "media_R")], t[(m, esp, "diferencia")], 0.01)
        det = sum(t[(m, esp, f"explicado_{v}")] for v in simulador.VARIABLES[m])
        cerca("Identidades", f"Suma del detalle = explicado · {m} {esp}", det, t[(m, esp, "explicado")], 0.02)
tb = H["tabla_brechas"].set_index("anio")
for a in tb.index:
    cerca("Identidades", f"Brecha LU4 = Nariño − Colombia · {a}", tb.loc[a, "LU4"], datos.valor(ind, "Nariño", a, "LU4") - datos.valor(ind, "Colombia", a, "LU4"), 0.006)

# 4. Departamental ---------------------------------------------------------------------------------
n22 = d22[d22["cod_dane"] == "52"].iloc[0]
for k, v in zip(["TGP", "TO", "LU1", "LU2", "LU3", "LU4", "Latencia"], TABLA4[("Nariño", 2022)]):
    cerca("Departamental", f"Mapa 2022 · Nariño · {k} = Tabla 4", float(n22[k]), v, 0.005)
for a in sorted(dep["anio"].unique()):
    if ("Nariño", int(a)) in TABLA4:
        cerca("Departamental", f"Mapa {a} · Nariño · LU4 = Tabla 4", float(dep[(dep["anio"] == a) & (dep["cod_dane"] == "52")]["LU4"].iloc[0]),
              TABLA4[("Nariño", int(a))][5], 0.005)

# 5. Simulador -------------------------------------------------------------------------------------
for m in ("A", "B"):
    b = simulador.base_desde_tabla(ob, m)
    r0 = simulador.efecto_largo_plazo(b, {})
    chk("Simulador", f"Sin cierre el efecto es cero · {m}", abs(r0["delta_pp"]) < 1e-12, r0["delta_pp"], 0)
    r1 = simulador.efecto_largo_plazo(b, {v: 1 for v in b.contribuciones})
    cerca("Simulador", f"Cierre total = − componente explicado · {m}", r1["delta_pp"], -b.explicado, 0.02)
    rx = simulador.efecto_largo_plazo(b, {v: 5 for v in b.contribuciones})            # fuera de rango: debe acotarse
    cerca("Simulador", f"Fracciones fuera de rango se acotan a 100 % · {m}", rx["delta_pp"], r1["delta_pp"], 1e-9)
    rn = simulador.efecto_largo_plazo(b, {v: -3 for v in b.contribuciones})
    chk("Simulador", f"Fracciones negativas se acotan a 0 · {m}", abs(rn["delta_pp"]) < 1e-12, rn["delta_pp"], 0)
    k = max(b.contribuciones, key=lambda v: abs(b.contribuciones[v]))
    serie = [simulador.efecto_largo_plazo(b, {k: s / 10})["delta_pp"] for s in range(11)]
    mono = all(x >= y for x, y in zip(serie, serie[1:])) if b.contribuciones[k] > 0 else all(x <= y for x, y in zip(serie, serie[1:]))
    chk("Simulador", f"Respuesta monótona en la fracción de cierre · {m} · {k}", mono)
    chk("Simulador", f"|efecto| ≤ suma de |contribuciones| · {m}", abs(r1["delta_pp"]) <= sum(abs(x) for x in b.contribuciones.values()) + 1e-9)
chk("Simulador", "Canal de inversión acotado a [0, 1]", simulador.cierre_por_inversion(1e6, 1e6) == 1.0 and simulador.cierre_por_inversion(-5, 1) == 0.0)
cerca("Simulador", "Canal de inversión: 10 % × 0,5 = 5 % de cierre", simulador.cierre_por_inversion(10, 0.5), 0.05, 1e-12)
tr = simulador.trayectoria(-1.0, 3, 10, "permanente")
cerca("Simulador", "Impulso-respuesta permanente parte de 0", tr["respuesta_pp"].iloc[0], 0.0, 1e-12)
cerca("Simulador", "A la vida media se alcanza el 50 % del efecto", tr.loc[tr["periodo"] == 3, "porcentaje_del_efecto"].iloc[0], 50.0, 1e-9)
chk("Simulador", "La respuesta permanente nunca sobrepasa el efecto de largo plazo", (tr["respuesta_pp"].abs() <= 1.0 + 1e-12).all())
tt = simulador.trayectoria(-1.0, 3, 10, "transitorio")
chk("Simulador", "La respuesta transitoria decae monótonamente", (tt["respuesta_pp"].abs().diff().dropna() <= 1e-12).all())
te = simulador.trayectoria(-1.0, 1e9, 1e9, "permanente")
chk("Simulador", "Parámetros extremos se acotan (sin explosión)", len(te) <= 21 and te["respuesta_pp"].abs().max() <= 1.0, len(te), "≤ 21 periodos")

# 6. Asistente -------------------------------------------------------------------------------------
fichas = asistente.construir_fichas(ind, zs, dis, ob, val, dep)
from src import contenido  # noqa: E402
idx = asistente.indice_completo(datos, contenido)
chk("Asistente", "Corpus del modelo RAG con artículo, referencias, fichas y conocimiento de la app",
    {p.get("kind") for p in idx.pasajes} >= {"texto", "referencia", "dato", "conocimiento", "app"}, len(idx.pasajes), "cinco fuentes")
chk("Asistente", "Fichas de datos generadas desde los CSV", len(fichas) >= 80, len(fichas), "≥ 80")
f23 = next(f for f in fichas if f["sub"] == "Tabla 4 · Nariño 2023" and f["lang"] == "es")
chk("Asistente", "Ficha Tabla 4 · Nariño 2023 copia LU4 de la tabla", f23["valores"]["LU4"] == datos.fmt(datos.valor(ind, "Nariño", 2023, "LU4"), 2, " %"),
    f23["valores"]["LU4"], datos.fmt(datos.valor(ind, "Nariño", 2023, "LU4"), 2, " %"))
CASOS = [("¿Qué es la LUA 1?", "tasa de desocupación"), ("¿Cuánto es la latencia en la zona rural de Nariño?", "86,6"),
         ("¿Por qué la brecha cambia de signo entre LU1 y LU4?", "cambia de signo"),
         ("¿Qué explica la descomposición de Oaxaca-Blinder?", "38,3"), ("¿Cómo funciona el simulador?", "no reestima"),
         ("¿Quiénes integran el equipo y qué rol tiene cada uno?", "Betancourt"), ("¿Cuánto fue LU4 en Nariño en 2023?", "24,70"),
         ("What was LU4 in Nariño in 2025?", "23.43"), ("¿Cuál es el LU4 de Antioquia?", "19,2")]
for preg, esperado in CASOS:
    r = asistente.consultar(idx, preg)
    resp = asistente.respuesta_extractiva(r["hits"], r["q"], ent=r["ent"], idioma=r["idioma"]) if r["hits"] else ""
    chk("Asistente", f"Responde «{preg}»", esperado in resp, resp[:90] + "…", f"contiene «{esperado}»")
r = asistente.consultar(idx, "¿Y en Colombia?", ["¿Cuánto fue LU4 en Nariño en 2025?"])
resp = asistente.respuesta_extractiva(r["hits"], r["q"], ent=r["ent"], idioma=r["idioma"]) if r["hits"] else ""
chk("Asistente", "Pregunta de seguimiento «¿Y en Colombia?» tras LU4 de Nariño 2025", "19,15" in resp, resp[:90] + "…", "contiene «19,15»")
for preg in ("¿Cuál es la capital de Francia?", "¿Quién ganó el mundial de fútbol?", "What is the population of Japan?"):
    r = asistente.consultar(idx, preg)
    chk("Asistente", f"Rechaza pregunta fuera del artículo: «{preg}»", not r["hits"], "rechazada" if not r["hits"] else "respondida", "rechazada")
from scripts import evaluar_asistente  # noqa: E402
for nombre, ruta, minimo in (("ajuste", evaluar_asistente.CASOS, 0.9), ("control", evaluar_asistente.CONTROL, 0.85),
                             ("dudas abiertas", evaluar_asistente.AMPLIA, 0.85), ("preguntas nuevas", evaluar_asistente.CIEGA, 0.8)):
    ev = evaluar_asistente.evaluar(idx, ruta=ruta)
    chk("Asistente", f"Exactitud en el conjunto de {nombre} ({ev['n']} preguntas)", ev["exactitud"] >= minimo,
        f"{ev['aciertos']}/{ev['n']}", f"≥ {minimo:.0%}")
r = asistente.consultar(idx, "Compara LU4 de Nariño y Colombia en 2024")
resp = asistente.respuesta_extractiva(r["hits"], r["q"], ent=r["ent"], idioma=r["idioma"])
chk("Asistente", "Comparación entre territorios con el valor de cada ficha", "27,02" in resp and "20,69" in resp, resp[:90] + "…", "27,02 y 20,69")
pag = (RAIZ / "paginas" / "asistente_pagina.py").read_text(encoding="utf-8")
chk("Asistente", "Título «Asistente investigativo (modelo RAG)» en la página y en la navegación",
    'TITULO = "Asistente investigativo (modelo RAG)"' in pag and "Asistente investigativo (modelo RAG)" in (RAIZ / "app.py").read_text(encoding="utf-8"))
chk("Asistente", "Sin clave de API funciona en modo extractivo", asistente.clave_api(None) is None or bool(os.environ.get("ANTHROPIC_API_KEY")))

# 7. Mapa ------------------------------------------------------------------------------------------
from src import territorio  # noqa: E402

NOMBRES = tuple(zip(d22["cod_dane"], d22["departamento"]))
ISO_INV = {v: k for k, v in mapas.ISO_A_DANE.items()}


def _cuadro(i: int, multi: bool = False) -> dict:
    x, y = -78 + (i % 6) * 1.8, -3 + (i // 6) * 2.2
    anillo = [[x, y], [x + 1.5, y], [x + 1.5, y + 1.8], [x, y + 1.8], [x, y]]
    return {"type": "MultiPolygon", "coordinates": [[anillo], [[[a + 0.1, b + 0.1] for a, b in anillo]]]} if multi else \
        {"type": "Polygon", "coordinates": [anillo]}


FORMATOS = {
    "códigos DANE (gist, MGN)": lambda i, c, n: {"DPTO": c, "NOMBRE_DPT": n.upper()},
    "códigos ISO 3166-2 (geoBoundaries)": lambda i, c, n: {"shapeISO": f"CO-{ISO_INV[c]}", "shapeName": n, "shapeGroup": "COL"},
    "Natural Earth (con otro país)": lambda i, c, n: {"iso_3166_2": f"CO-{ISO_INV[c]}", "adm0_a3": "COL", "name": n},
    "solo nombres (con alias)": lambda i, c, n: {"NAME_1": {"11": "Santafé de Bogotá D.C.", "88": "Archipiélago de San Andrés"}.get(c, n)},
}
with tempfile.TemporaryDirectory() as tmp:
    for nombre_f, props in FORMATOS.items():
        feats = [{"type": "Feature", "properties": props(i, c, n), "geometry": _cuadro(i, multi=(i % 5 == 0))}
                 for i, (c, n) in enumerate(NOMBRES)]
        if "Natural" in nombre_f:
            feats.append({"type": "Feature", "properties": {"iso_3166_2": "PE-LIM", "adm0_a3": "PER", "name": "Lima"}, "geometry": _cuadro(40)})
        ruta_f = Path(tmp) / f"{abs(hash(nombre_f))}.geojson"
        ruta_f.write_text(json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8")
        try:
            g = mapas.cargar_geometria(str(ruta_f), NOMBRES)
            chk("Mapa", f"Geometría en formato «{nombre_f}»: 33 departamentos identificados", len(g) == 33 and set(g) == set(d22["cod_dane"]),
                len(g), 33)
        except Exception as e:
            chk("Mapa", f"Geometría en formato «{nombre_f}»: 33 departamentos identificados", False, f"{type(e).__name__}: {e}", 33)
    geo_prueba = g
x0, x1, y0, y1 = mapas.RECUADRO["caja"]
sa = [p for r in geo_prueba[mapas.SAN_ANDRES]["anillos"] for p in r]
chk("Mapa", "San Andrés se reubica dentro del recuadro insular", all(x0 <= x <= x1 and y0 <= y <= y1 for x, y in sa), "", "dentro del recuadro")
enclave = {"type": "FeatureCollection", "features": [
    {"type": "Feature", "properties": {"DPTO": "25"}, "geometry": {"type": "Polygon", "coordinates": [
        [[-75, 4], [-73, 4], [-73, 6], [-75, 6], [-75, 4]], [[-74.3, 4.5], [-74.0, 4.5], [-74.0, 4.8], [-74.3, 4.8], [-74.3, 4.5]]]}},
    {"type": "Feature", "properties": {"DPTO": "11"}, "geometry": {"type": "Polygon", "coordinates": [
        [[-74.3, 4.5], [-74.0, 4.5], [-74.0, 4.8], [-74.3, 4.8], [-74.3, 4.5]]]}}]
    + [{"type": "Feature", "properties": {"DPTO": c}, "geometry": _cuadro(i)} for i, c in enumerate(d22["cod_dane"]) if c not in ("11", "25")]}
with tempfile.TemporaryDirectory() as tmp:
    rf = Path(tmp) / "enclave.geojson"
    rf.write_text(json.dumps(enclave), encoding="utf-8")
    ge = mapas.cargar_geometria(str(rf), NOMBRES)
orden_geo = list(ge)
chk("Mapa", "Enclave (Bogotá) se dibuja después de Cundinamarca y sin huecos", orden_geo.index("11") > orden_geo.index("25")
    and len(ge["25"]["anillos"]) == 1, f"posiciones {orden_geo.index('25')} → {orden_geo.index('11')}", "Bogotá encima")
chk("Mapa", "Interpolación de color: extremos de la escala", mapas.color_en(mapas.ESCALA_CALIDA, 0) == "#f7ebdd" and
    mapas.color_en(mapas.ESCALA_CALIDA, 1) == "#7e2714" and mapas.color_en(mapas.ESCALA_CALIDA, 7) == "#7e2714")
chk("Mapa", "Interpolación de color: punto medio de la escala divergente es neutro", mapas.color_en(mapas.ESCALA_DIVERGENTE, 0.5) == "#f7f3ea")
nac22 = datos.valor(ind, "Colombia", 2022, "LU4")
for modo in territorio.MODOS:
    pr = territorio.preparar(d22, "LU4", modo, nac22, True)
    chk("Mapa", f"Modo «{territorio.MODOS[modo]}»: valor para los 33 departamentos", len(pr["valores"]) == 33 and len(pr["textos"]) == 33,
        len(pr["valores"]), 33)
    if modo == "narino":
        cerca("Mapa", "Modo diferencia: Nariño = 0", pr["valores"]["52"], 0.0, 1e-12)
    fig = mapas.coropleta(geo_prueba, pr["valores"], pr["textos"], pr["escala"], pr["zmin"], pr["zmax"], pr["barra"], pr["atenuados"],
                          etiqueta_narino=pr["etiqueta"], centrar_cero=pr["centrar"])
    chk("Mapa", f"Modo «{territorio.MODOS[modo]}»: 33 polígonos + contorno de Nariño + barra de color", len(fig.data) == 35, len(fig.data), 35)
    chk("Mapa", f"Modo «{territorio.MODOS[modo]}»: sin Mapbox, teselas ni proyecciones externas",
        all(getattr(t_, "type", "scatter") == "scatter" for t_ in fig.data))
p_lu1, n_r = territorio.puesto(d22, "LU1")
p_lu4, _ = territorio.puesto(d22, "LU4")
orden_lu1 = d22[d22["publicacion_anual_dane"]].sort_values("LU1", ascending=False)["cod_dane"].tolist()
chk("Mapa", "Puesto de Nariño en LU1 coherente con el orden", orden_lu1.index("52") + 1 == p_lu1 and n_r == 24, f"{p_lu1} de {n_r}", "")
chk("Mapa", "Nariño sube de puesto entre LU1 y LU4 (2022)", p_lu4 < p_lu1, f"LU1 {p_lu1} → LU4 {p_lu4}", "puesto LU4 < puesto LU1")
pc = territorio.percentiles(d22, ["LU1", "LU2", "LU3", "LU4"])
chk("Mapa", "Posiciones relativas en [0, 1] para los 33 departamentos", bool(((pc >= 0) & (pc <= 1)).all().all()) and len(pc) == 33)
ruta = mapas.archivo_geo()
if ruta is None:
    chk("Mapa", "Geometría real de Colombia presente en data/geo/", None, "falta: ejecutar scripts/descargar_geo.py", "archivo local")
else:
    try:
        geo_real = mapas.cargar_geometria(str(ruta), NOMBRES)
        falt = mapas.faltantes(geo_real, d22)
        chk("Mapa", "Geometría real de Colombia presente en data/geo/", True, ruta.name, "archivo local")
        chk("Mapa", "Los 33 departamentos tienen polígono en la geometría real", not falt, ", ".join(falt) or "todos", "todos")
    except Exception as e:
        chk("Mapa", "Geometría real de Colombia legible", False, f"{type(e).__name__}: {e}", "legible")

# 8. Diseño ----------------------------------------------------------------------------------------
for nombre, c1, c2 in estilos.PARES_CONTRASTE:
    r = estilos.contraste(c1, c2)
    chk("Diseño", f"Contraste WCAG · {nombre}", r >= 4.5, f"{r:.2f}:1", "≥ 4,5:1")

# 9. Páginas (Streamlit simulado) -----------------------------------------------------------------
STUB = r'''
import os
__version__ = "1.46.0"
PAGINA = os.environ["PAGINA"]; LOG = []
class _C:
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def __getattr__(self, n): return globals().get(n, _noop)
def _noop(*a, **k): return _C()
def __getattr__(n): return _noop
def columns(spec, **k): return [_C() for _ in range(spec if isinstance(spec, int) else len(spec))]
def tabs(l): return [_C() for _ in l]
def radio(label, opts, index=0, format_func=str, **k): opts = list(opts); [format_func(o) for o in opts]; return opts[index]
selectbox = radio
def segmented_control(label, opts, default=None, **k): return default
def slider(label, mn, mx, value=None, step=None, **k): return mn if value is None else value
def toggle(label, value=False, **k): return value
checkbox = toggle
def button(*a, **k): return False
def chat_input(*a, **k): return os.environ.get("PREGUNTA")
def plotly_chart(fig, **k):
    if hasattr(fig, "to_dict"): fig.to_dict()
    LOG.append("chart")
def markdown(*a, **k): pass
def dataframe(df, **k): getattr(df, "to_html", lambda: None)()
def cache_data(f=None, **k): return f if f else (lambda g: g)
cache_resource = cache_data
class _SS(dict):
    __getattr__ = dict.get
    def __setattr__(s, k, v): s[k] = v
session_state = _SS()
class _Sec:
    def __contains__(s, k): raise FileNotFoundError
secrets = _Sec(); sidebar = _C()
class Page:
    def __init__(self, fn, title=None, icon=None, url_path=None, default=False): self.fn, self.url_path = fn, url_path
    def run(self): self.fn()
def navigation(p, **k):
    for x in [x for g in p.values() for x in g]:
        if x.url_path == PAGINA: return x
    raise SystemExit("página no encontrada: " + PAGINA)
'''
PAGINAS = ["portada", "equipo", "resultados-medicion", "resultados-estructura", "mapa", "simulador", "asistente", "metodologia"]
with tempfile.TemporaryDirectory() as tmp:
    (Path(tmp) / "streamlit").mkdir()
    (Path(tmp) / "streamlit" / "__init__.py").write_text(STUB, encoding="utf-8")
    extra = os.environ.get("AUDITORIA_PYTHONPATH", "")
    for p in PAGINAS:
        env = {**os.environ, "PAGINA": p, "PREGUNTA": "¿Qué es la latencia?",
               "PYTHONPATH": os.pathsep.join(x for x in [tmp, extra, str(RAIZ)] if x)}
        cod = "import runpy, streamlit as st; runpy.run_path('app.py', run_name='__main__'); print(len(st.LOG))"
        r = subprocess.run([sys.executable, "-c", cod], cwd=RAIZ, env=env, capture_output=True, text=True, timeout=300)
        err = (r.stderr.strip().splitlines() or [""])[-1]
        chk("Páginas", f"La página «{p}» se ejecuta sin errores", r.returncode == 0,
            f"{r.stdout.strip() or 0} gráficos" if r.returncode == 0 else err[:160], "sin errores")

# 10. Código --------------------------------------------------------------------------------------
import ast  # noqa: E402
import py_compile  # noqa: E402

fuentes = [RAIZ / "app.py", *sorted((RAIZ / "src").glob("*.py")), *sorted((RAIZ / "paginas").glob("*.py")),
           RAIZ / "scripts" / "auditoria.py", RAIZ / "scripts" / "descargar_geo.py"]
for f in fuentes:
    rel = f.relative_to(RAIZ)
    try:
        py_compile.compile(str(f), doraise=True)
        ok_c = True
    except py_compile.PyCompileError as e:
        ok_c = False
    chk("Código", f"Compila sin errores · {rel}", ok_c)
    arbol = ast.parse(f.read_text(encoding="utf-8"))
    usados = {n.id for n in ast.walk(arbol) if isinstance(n, ast.Name)}
    for n in ast.walk(arbol):
        if isinstance(n, ast.Attribute):
            b = n
            while isinstance(b, ast.Attribute):
                b = b.value
            if isinstance(b, ast.Name):
                usados.add(b.id)
    sin_uso = [(a.asname or a.name).split(".")[0] for n in ast.walk(arbol) if isinstance(n, (ast.Import, ast.ImportFrom))
               and not (isinstance(n, ast.ImportFrom) and n.module == "__future__") for a in n.names
               if (a.asname or a.name).split(".")[0] not in usados]
    chk("Código", f"Sin importaciones sin uso · {rel}", not sin_uso, ", ".join(sin_uso) or "ninguna", "ninguna")
    texto_f = f.read_text(encoding="utf-8")
    marcas = [m for m in ("TODO", "FIXME", "XXX", "breakpoint(") if m in texto_f and f.name != "auditoria.py"]
    chk("Código", f"Sin marcadores pendientes ni depuración · {rel}", not marcas, ", ".join(marcas) or "ninguno", "ninguno")
for f in sorted((RAIZ / "paginas").glob("*.py")):
    if f.name != "__init__.py":
        arbol = ast.parse(f.read_text(encoding="utf-8"))
        chk("Código", f"La página define render() · {f.name}", any(isinstance(n, ast.FunctionDef) and n.name == "render" for n in arbol.body))

# Reporte ------------------------------------------------------------------------------------------
fecha = time.strftime("%Y-%m-%d %H:%M")
salida = RAIZ / "data" / "auditoria"
salida.mkdir(parents=True, exist_ok=True)
(salida / "auditoria.json").write_text(json.dumps({"fecha": fecha, "verificaciones": R}, ensure_ascii=False, indent=1), encoding="utf-8")
sup, fal, pen = (sum(1 for r in R if r["estado"] == e) for e in ("Superada", "Fallida", "Pendiente"))
grupos = list(dict.fromkeys(r["grupo"] for r in R))
def _version(paquete: str) -> str:
    try:
        from importlib.metadata import version
        return version(paquete)
    except Exception:
        return "no instalado"


entorno = f"Python {sys.version.split()[0]} · streamlit {_version('streamlit')} · plotly {_version('plotly')} · pandas {_version('pandas')}"
lineas = [f"# Auditoría de la aplicación", "", f"Fecha: {fecha} · {entorno}", "",
          "Ejecute `python scripts/auditoria.py` tras instalar `requirements.txt` para repetirla en su entorno: con Plotly instalado, "
          "la prueba de páginas valida además cada figura contra el esquema de Plotly.", "",
          f"**{sup} de {len(R)} verificaciones superadas** · {fal} fallidas · {pen} pendientes.", "",
          "| Grupo | Verificaciones | Superadas | Fallidas | Pendientes |", "|---|---|---|---|---|"]
for g in grupos:
    x = [r for r in R if r["grupo"] == g]
    lineas.append(f"| {g} | {len(x)} | {sum(r['estado'] == 'Superada' for r in x)} | {sum(r['estado'] == 'Fallida' for r in x)} | "
                  f"{sum(r['estado'] == 'Pendiente' for r in x)} |")
lineas += ["", "## Detalle", "", "| Grupo | Verificación | Obtenido | Esperado | Estado |", "|---|---|---|---|---|"]
lineas += [f"| {r['grupo']} | {r['verificacion']} | {r['obtenido'].replace('|', '/')} | {r['esperado']} | {r['estado']} |" for r in R]
(RAIZ / "AUDITORIA.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")
print(f"Auditoría: {sup}/{len(R)} superadas · {fal} fallidas · {pen} pendientes → AUDITORIA.md")
for r in R:
    if r["estado"] != "Superada":
        print(f"  [{r['estado']}] {r['grupo']} · {r['verificacion']}: {r['obtenido']} (esperado {r['esperado']})")
sys.exit(1 if fal else 0)

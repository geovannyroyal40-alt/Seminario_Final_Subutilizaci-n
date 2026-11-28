"""Cálculos de la página territorial: valores por modo de comparación, posiciones relativas y textos emergentes.

Sin dependencias de Streamlit ni de Plotly, para que la auditoría los pruebe directamente.
"""
from __future__ import annotations

import pandas as pd

from src.datos import fmt, fmt_signo
from src.mapas import ESCALA_CALIDA, ESCALA_DIVERGENTE, ESCALA_FRIA, NARINO

MODOS = {"nivel": "Nivel del indicador", "narino": "Diferencia frente a Nariño", "nacional": "Diferencia frente al total nacional"}
CORTO = {"LU1": "LU1", "LU2": "LU2", "LU3": "LU3", "LU4": "LU4", "Latencia": "Latencia", "TGP": "TGP", "TO": "TO", "pct_SIH": "% SIH"}


def posicion(valor: float, referencia: pd.Series) -> float:
    """Posición relativa de `valor` en la distribución de referencia (0 = menor, 1 = mayor; empates a la mitad)."""
    ref = referencia.dropna()
    if ref.empty or valor != valor:
        return float("nan")
    menores, iguales = float((ref < valor).sum()), float((ref == valor).sum())
    return (menores + 0.5 * iguales - 0.5) / max(len(ref) - 1, 1) if iguales else menores / max(len(ref) - 1, 1)


def puesto(df: pd.DataFrame, col: str, cod: str = NARINO) -> tuple[int, int]:
    """Puesto (1 = valor más alto) del departamento entre los representativos, y número de representativos."""
    rep = df[df["publicacion_anual_dane"]].sort_values(col, ascending=False).reset_index(drop=True)
    idx = rep.index[rep["cod_dane"] == cod]
    return (int(idx[0]) + 1 if len(idx) else 0), len(rep)


def preparar(d: pd.DataFrame, variable: str, modo: str, nacional: float, atenuar: bool) -> dict:
    """Valores, escala y textos para la coropleta según el modo de comparación."""
    rep = d[d["publicacion_anual_dane"]]
    n_val = float(d.loc[d["cod_dane"] == NARINO, variable].iloc[0]) if (d["cod_dane"] == NARINO).any() else float("nan")
    base = d.set_index("cod_dane")[variable]
    if modo == "narino":
        valores = base - n_val
        ref = rep[variable] - n_val
        escala, centrar, barra = ESCALA_DIVERGENTE, True, f"{CORTO[variable]} − Nariño (pp)"
    elif modo == "nacional" and nacional == nacional:
        valores = base - nacional
        ref = rep[variable] - nacional
        escala, centrar, barra = ESCALA_DIVERGENTE, True, f"{CORTO[variable]} − nacional (pp)"
    else:
        valores, ref = base, rep[variable]
        escala = ESCALA_FRIA if variable in ("TGP", "TO") else ESCALA_CALIDA
        centrar, barra = False, f"{CORTO[variable]} (%)"
    no_rep = set(d.loc[~d["publicacion_anual_dane"], "cod_dane"])
    textos = {}
    for _, r in d.iterrows():
        v = r[variable]
        p, n = puesto(d, variable, r["cod_dane"]) if r["publicacion_anual_dane"] else (0, len(rep))
        lineas = [f"<b>{r['departamento']}</b>", f"{CORTO[variable]}: {fmt(v, 1, ' %')}"]
        if r["cod_dane"] != NARINO:
            lineas.append(f"Frente a Nariño: {fmt_signo(v - n_val, 1, ' pp')}")
        if nacional == nacional:
            lineas.append(f"Frente al total nacional: {fmt_signo(v - nacional, 1, ' pp')}")
        lineas.append(f"Puesto: {p} de {n}" if p else "Sin publicación anual del DANE: muestra no representativa")
        textos[r["cod_dane"]] = "<br>".join(lineas)
    p_n, n_rep = puesto(d, variable)
    return {"valores": valores.to_dict(), "textos": textos, "escala": escala, "centrar": centrar, "barra": barra,
            "zmin": float(ref.min()), "zmax": float(ref.max()), "atenuados": no_rep if atenuar else set(),
            "narino": n_val, "puesto": p_n, "n_rep": n_rep,
            "etiqueta": f"Nariño · {fmt(n_val, 1, ' %')} · puesto {p_n} de {n_rep}"}


def percentiles(d: pd.DataFrame, columnas: list[str]) -> pd.DataFrame:
    """Posición relativa de cada departamento en cada indicador, respecto de los departamentos representativos."""
    rep = d[d["publicacion_anual_dane"]]
    out = pd.DataFrame(index=d.index)
    for c in columnas:
        out[c] = [posicion(v, rep[c]) for v in d[c]]
    return out.clip(0, 1)

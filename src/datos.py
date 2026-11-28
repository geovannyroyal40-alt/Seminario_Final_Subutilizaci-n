"""Carga de datos y utilidades de formato.

Todos los archivos de `data/articulo/` provienen del artículo final o de la corrida auditada de la GEIH
(2022–2025) que lo respalda; `data/departamental/` contiene el cálculo complementario por departamento
con el mismo protocolo. La aplicación no estima modelos: solo lee, presenta y combina estos resultados.
"""
from __future__ import annotations

import json
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pandas as pd
import streamlit as st

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "data"
ARTICULO = DATOS / "articulo"
DEPARTAMENTAL = DATOS / "departamental"
GEO = DATOS / "geo"

INDICADORES = {
    "LU1": "LU1 · Tasa de desocupación",
    "LU2": "LU2 · Desocupación + subempleo por horas",
    "LU3": "LU3 · Desocupación + fuerza de trabajo potencial",
    "LU4": "LU4 · Medida compuesta de subutilización",
    "Latencia": "Latencia · Subutilización que LU1 no registra",
    "TGP": "TGP · Tasa global de participación",
    "TO": "TO · Tasa de ocupación",
    "pct_SIH": "Peso del subempleo por horas en la subutilización",
}


def fmt(valor: float | None, decimales: int = 1, sufijo: str = "") -> str:
    """Número con coma decimal, punto de miles y redondeo comercial (19,15 → 19,2), como en el artículo."""
    if valor is None or pd.isna(valor):
        return "—"
    q = Decimal(str(round(float(valor), 8))).quantize(Decimal(1).scaleb(-decimales), rounding=ROUND_HALF_UP)
    entero, _, dec = f"{abs(q):,.{decimales}f}".partition(".")
    texto = entero.replace(",", ".") + ("," + dec if dec else "")
    return ("−" if q < 0 else "") + texto + sufijo


def fmt_signo(valor: float, decimales: int = 2, sufijo: str = "") -> str:
    """Como `fmt`, con signo + explícito para valores positivos."""
    return ("+" if round(float(valor), decimales) > 0 else "") + fmt(valor, decimales, sufijo)


@st.cache_data(show_spinner=False)
def indicadores() -> pd.DataFrame:
    """Nariño y Colombia, 2021–2025: Tabla 4 del artículo, cotas estrictas y composición."""
    return pd.read_csv(ARTICULO / "indicadores_narino_colombia.csv")


@st.cache_data(show_spinner=False)
def zona_sexo() -> pd.DataFrame:
    return pd.read_csv(ARTICULO / "zona_sexo_2022_2025.csv")


@st.cache_data(show_spinner=False)
def disimilitud() -> pd.DataFrame:
    return pd.read_csv(ARTICULO / "disimilitud.csv")


@st.cache_data(show_spinner=False)
def oaxaca() -> pd.DataFrame:
    return pd.read_csv(ARTICULO / "oaxaca_blinder_2022_2025.csv")


@st.cache_data(show_spinner=False)
def validacion() -> pd.DataFrame:
    """LU1, TGP y TO del artículo frente a las cifras anuales publicadas por el DANE (sección 7.1)."""
    return pd.read_csv(ARTICULO / "validacion_dane.csv")


@st.cache_data(show_spinner=False)
def corpus() -> list[dict]:
    with open(ARTICULO / "corpus_articulo.json", encoding="utf-8") as fh:
        return json.load(fh)


@st.cache_data(show_spinner=False)
def departamental() -> pd.DataFrame:
    """Une todos los CSV de `data/departamental/` (un año o varios). El código DANE se conserva con dos dígitos."""
    partes = [pd.read_csv(f, dtype={"cod_dane": str}) for f in sorted(DEPARTAMENTAL.glob("indicadores_departamentales_*.csv"))]
    if not partes:
        return pd.DataFrame()
    df = pd.concat(partes, ignore_index=True).drop_duplicates(["cod_dane", "anio"], keep="last")
    df["cod_dane"] = df["cod_dane"].str.zfill(2)
    return df.sort_values(["anio", "cod_dane"]).reset_index(drop=True)


def valor(df: pd.DataFrame, territorio: str, anio: int, col: str) -> float:
    fila = df[(df["territorio"] == territorio) & (df["anio"] == anio)]
    return float(fila[col].iloc[0]) if len(fila) else float("nan")


def ob(modelo: str, componente: str, especificacion: str = "logit", campo: str = "valor_pp") -> float:
    t = oaxaca()
    fila = t[(t["modelo"] == modelo) & (t["especificacion"] == especificacion) & (t["componente"] == componente)]
    return float(fila[campo].iloc[0]) if len(fila) else float("nan")

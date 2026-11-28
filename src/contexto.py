"""Datos y hallazgos compartidos por todas las páginas (se cargan una vez por sesión del servidor)."""
from __future__ import annotations

import streamlit as st

from src import datos, hallazgos


@st.cache_data(show_spinner=False)
def H() -> dict:
    """Hallazgos del artículo calculados desde los datos (ver src/hallazgos.py)."""
    return hallazgos.calcular(datos.indicadores(), datos.zona_sexo(), datos.oaxaca(), datos.validacion())


def rango(par: tuple, dec: int = 1, suf: str = " %", signo: bool = False) -> str:
    """«entre a y b» con el formato del artículo."""
    f = datos.fmt_signo if signo else datos.fmt
    a, b = par
    return f"{f(a, dec, suf)} y {f(b, dec, suf)}"


def rango_abs(par: tuple, dec: int = 2) -> str:
    """Rango de valores negativos expresado de menor a mayor magnitud: «−2,86 y −5,54»."""
    a, b = sorted(par, key=abs)
    return f"{datos.fmt(a, dec)} y {datos.fmt(b, dec)}"


def rango_el(par: tuple, dec: int = 0, suf: str = " %") -> str:
    """«el a % y el b %», para proporciones: «entre el 73 % y el 78 %»."""
    a, b = par
    return f"el {datos.fmt(a, dec, suf)} y el {datos.fmt(b, dec, suf)}"

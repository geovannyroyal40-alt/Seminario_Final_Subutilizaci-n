"""Estilo académico sobrio: tipografía serif para títulos, paleta institucional y tarjetas de indicadores."""
import re

import streamlit as st


def _version() -> tuple:
    return tuple(int(x) for x in re.findall(r"\d+", st.__version__)[:2])


# Ancho completo compatible con versiones antiguas (use_container_width) y nuevas (width="stretch") de Streamlit.
ANCHO = {"width": "stretch"} if _version() >= (1, 50) else {"use_container_width": True}

AZUL, ROJO, TINTA, GRIS = "#1f3a5f", "#a23b2a", "#1d2433", "#6b7280"
NARINO, COLOMBIA = "#a23b2a", "#1f3a5f"
COMPONENTES = {"Desocupados": "#1f3a5f", "Subocupados por horas": "#d4a03a", "Fuerza de trabajo potencial": "#6b917e"}

CSS = f"""
<style>
:root {{ --azul:{AZUL}; --rojo:{ROJO}; --tinta:{TINTA}; --gris:{GRIS}; --linea:#e5e1d8; --papel:#fbfaf7; }}
html, body, [class*="css"] {{ color: var(--tinta); }}
h1, h2, h3, h4 {{ font-family: Georgia, 'Times New Roman', serif !important; color: var(--tinta); letter-spacing: -0.01em; }}
.block-container {{ padding-top: 2.2rem; max-width: 1180px; }}
.encabezado {{ border-bottom: 3px solid var(--azul); padding-bottom: .9rem; margin-bottom: 1.2rem; }}
.encabezado .sup {{ text-transform: uppercase; letter-spacing: .12em; font-size: .74rem; color: var(--gris); }}
.encabezado h1 {{ font-size: 2.05rem; line-height: 1.15; margin: .25rem 0 .2rem 0; }}
.encabezado .sub {{ font-family: Georgia, serif; font-style: italic; font-size: 1.08rem; color: #374151; }}
.kpi {{ background: var(--papel); border: 1px solid var(--linea); border-top: 3px solid var(--azul); border-radius: 6px;
        padding: .85rem 1rem; height: 100%; }}
.kpi.rojo {{ border-top-color: var(--rojo); }}
.kpi .et {{ font-size: .78rem; color: var(--gris); text-transform: uppercase; letter-spacing: .06em; }}
.kpi .v {{ font-family: Georgia, serif; font-size: 1.85rem; font-weight: 700; line-height: 1.2; }}
.kpi .d {{ font-size: .86rem; color: #374151; }}
.tarjeta {{ background: #fff; border: 1px solid var(--linea); border-radius: 6px; padding: .9rem 1.05rem; margin-bottom: .7rem; height: 100%; }}
.tarjeta h4 {{ margin: 0 0 .35rem 0; font-size: 1.02rem; }}
.tarjeta p {{ margin: 0; font-size: .95rem; line-height: 1.5; }}
.persona {{ border-left: 3px solid var(--azul); padding: .2rem 0 .2rem .8rem; margin-bottom: .8rem; }}
.persona .n {{ font-family: Georgia, serif; font-weight: 700; font-size: 1.02rem; }}
.persona .r {{ color: var(--rojo); font-size: .9rem; font-weight: 600; }}
.persona .x {{ color: #4b5563; font-size: .86rem; }}
.nota {{ font-size: .84rem; color: var(--gris); border-top: 1px solid var(--linea); padding-top: .45rem; margin-top: .4rem; }}
.aviso {{ background: #fff8eb; border: 1px solid #f0d9a8; border-radius: 6px; padding: .7rem .9rem; font-size: .9rem; }}
.lectura {{ background: var(--papel); border-left: 3px solid var(--rojo); padding: .7rem .95rem; font-size: .95rem; line-height: 1.55; margin: .4rem 0 1rem 0; }}
.pie {{ font-size: .8rem; color: var(--gris); border-top: 1px solid var(--linea); margin-top: 2.5rem; padding-top: .7rem; }}
[data-testid="stSidebar"] {{ background: #f4f2ec; }}
[data-testid="stSidebar"] h2 {{ font-size: 1.15rem; }}
</style>
"""


def aplicar() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def kpi(etiqueta: str, valor: str, detalle: str = "", rojo: bool = False) -> str:
    return f'<div class="kpi{" rojo" if rojo else ""}"><div class="et">{etiqueta}</div><div class="v">{valor}</div><div class="d">{detalle}</div></div>'


def lectura(texto: str) -> None:
    st.markdown(f'<div class="lectura"><b>Lectura.</b> {texto}</div>', unsafe_allow_html=True)


def nota(texto: str) -> None:
    st.markdown(f'<div class="nota">{texto}</div>', unsafe_allow_html=True)

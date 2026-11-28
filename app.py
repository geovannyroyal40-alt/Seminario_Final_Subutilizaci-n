"""Subutilización de la fuerza de trabajo en Nariño y Colombia (2021–2025) · Aplicación de resultados.

Ejecutar:  streamlit run app.py

Punto de entrada: configura la página, aplica el sistema visual y define la navegación. Cada página vive en
`paginas/`; los datos en `data/`; la lógica en `src/`. La aplicación presenta, visualiza y explica los
resultados del artículo; no reestima modelos.
"""
from pathlib import Path

import streamlit as st

from paginas import (asistente_pagina, equipo, mapa, metodologia, portada, resultados_estructura, resultados_medicion,
                     simulador_pagina)
from src import contenido, estilos

st.set_page_config(page_title="Subutilización laboral · Nariño y Colombia", page_icon="📊", layout="wide",
                   initial_sidebar_state="expanded")
estilos.aplicar()

PAGINAS = {
    "Presentación": [
        st.Page(portada.render, title="Portada", icon=":material/home:", url_path="portada", default=True),
        st.Page(equipo.render, title="Equipo, hipótesis y rúbrica", icon=":material/groups:", url_path="equipo"),
    ],
    "Resultados": [
        st.Page(resultados_medicion.render, title="I · Medición y latencia", icon=":material/monitoring:", url_path="resultados-medicion"),
        st.Page(resultados_estructura.render, title="II · Estructura y explicación", icon=":material/account_tree:", url_path="resultados-estructura"),
    ],
    "Herramientas": [
        st.Page(mapa.render, title="Mapa territorial", icon=":material/map:", url_path="mapa"),
        st.Page(simulador_pagina.render, title="Econometría planeativa", icon=":material/tune:", url_path="simulador"),
        st.Page(asistente_pagina.render, title="Asistente investigativo (modelo RAG)", icon=":material/forum:", url_path="asistente"),
    ],
    "Referencia": [
        st.Page(metodologia.render, title="Metodología y trazabilidad", icon=":material/menu_book:", url_path="metodologia"),
    ],
}

RAIZ = Path(__file__).resolve().parent
try:                                     # logotipo en la barra lateral (st.logo existe desde Streamlit 1.35)
    st.logo(str(RAIZ / "assets" / "logo.svg"), size="large", icon_image=str(RAIZ / "assets" / "icono.svg"))
except TypeError:                        # versiones sin el parámetro size
    st.logo(str(RAIZ / "assets" / "logo.svg"), icon_image=str(RAIZ / "assets" / "icono.svg"))

pagina = st.navigation(PAGINAS)

with st.sidebar:
    st.markdown(f'<div class="lateral-pie">{contenido.SEMINARIO}<br>Programa de Economía · Universidad de Nariño<br>'
                f'Asesor: {contenido.ASESOR}<br><br>Datos: GEIH-DANE · cálculos de los autores.</div>', unsafe_allow_html=True)

pagina.run()

st.markdown(f'<div class="pie">{contenido.TITULO} · {contenido.SEMINARIO} · Universidad de Nariño. Datos: GEIH-DANE; cálculos de los autores. '
            "La aplicación presenta resultados del artículo y no reestima modelos.</div>", unsafe_allow_html=True)

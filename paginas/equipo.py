"""Equipo investigador, hipótesis, enfoques y alineación con la rúbrica."""
import pandas as pd
import streamlit as st

from src import contenido, estilos


def render() -> None:
    estilos.titulo_pagina("Presentación", "Equipo, hipótesis y rúbrica",
                          f"{contenido.SEMINARIO} · Universidad de Nariño · Asesor: {contenido.ASESOR}.")

    estilos.seccion("Autoría", "Equipo investigador y roles", "Cada integrante asumió un componente sustantivo de la investigación.")
    cols = st.columns(3, gap="medium")
    for col, p in zip(cols, contenido.EQUIPO):
        col.markdown(estilos.persona(p["nombre"], p["rol"], p["detalle"], p["orcid"]), unsafe_allow_html=True)

    estilos.seccion("Diseño", "Tres hipótesis y tres enfoques",
                    "Cada hipótesis se contrasta con un enfoque distinto; las tres resultan consistentes con la evidencia.")
    cols = st.columns(3, gap="medium")
    for col, (cod, texto, estado), (enf, desc) in zip(cols, contenido.HIPOTESIS, contenido.ENFOQUES.items()):
        col.markdown(estilos.tarjeta(enf, f"{desc}<br><br><b>{cod}.</b> {texto}<br><br><i>{estado}</i>", cod), unsafe_allow_html=True)

    estilos.seccion("Evaluación", "Alineación con la rúbrica del seminario",
                    "Cómo responde el proyecto —artículo y productos tecnológicos— a cada criterio y dónde verificarlo en la aplicación.")
    rub = pd.DataFrame(contenido.RUBRICA, columns=["Criterio", "Peso", "Cómo lo atiende el proyecto", "Dónde verlo"])
    estilos.tabla(rub, "P.1", "Criterios de la rúbrica y evidencia en el proyecto")
    estilos.nota("<b>Nota.</b> Pesos tomados de la rúbrica del último entregable del Seminario de Investigación Regional 2.")

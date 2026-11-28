"""Metodología, glosario, limitaciones, trazabilidad de datos y auditoría de la aplicación."""
import json
import re

import pandas as pd
import streamlit as st

from src import contenido, estilos
from src.datos import DATOS


def render() -> None:
    estilos.titulo_pagina("Referencia", "Metodología y trazabilidad",
                          "Ficha técnica del estudio, conceptos, limitaciones declaradas, origen de cada dato de la aplicación y resultado "
                          "de la auditoría automática.")

    estilos.seccion("Ficha técnica", "Cómo se construyeron los resultados")
    ficha = [
        ("Fuente", "Microdatos de la Gran Encuesta Integrada de Hogares (GEIH) del DANE, 2021–2025, doce meses por año."),
        ("Unidad de análisis", "Persona de 15 años y más (población en edad de trabajar)."),
        ("Ponderación", "Factor de expansión mensual dividido entre los meses procesados del año (FEX_C18 en 2022–2025)."),
        ("Comparación", "Nariño frente al total nacional (Enfoques 1 y 2) y frente al resto del país (Enfoque 3)."),
        ("Auditoría de la base", "La base de 2022–2025 se reconstruyó desde los microdatos crudos y superó 145 verificaciones contra el artículo y el DANE."),
        ("Diseño", "Descriptivo y comparativo de cortes transversales repetidos; no establece causalidad."),
    ]
    cols = st.columns(3, gap="medium")
    for i, (t, x) in enumerate(ficha):
        cols[i % 3].markdown(estilos.tarjeta(t, x), unsafe_allow_html=True)

    c1, c2 = st.columns(2, gap="large")
    with c1:
        estilos.seccion("Conceptos", "Glosario")
        for k, v in contenido.GLOSARIO.items():
            with st.expander(k):
                st.markdown(v)
    with c2:
        estilos.seccion("Alcance", "Limitaciones declaradas")
        st.markdown('<div class="tarjeta sintesis"><ul>' + "".join(f"<li>{x}</li>" for x in contenido.LIMITACIONES) + "</ul></div>",
                    unsafe_allow_html=True)

    estilos.seccion("Trazabilidad", "Origen de cada archivo de datos de la aplicación")
    traz = pd.DataFrame([
        ("data/articulo/indicadores_narino_colombia.csv", "Tabla 4 del artículo; cotas estrictas y composición 2022–2025 de la base auditada; composición 2021 calculada de la Tabla 4"),
        ("data/articulo/validacion_dane.csv", "Sección 7.1 del artículo (LU1, TGP y TO frente al DANE)"),
        ("data/articulo/zona_sexo_2022_2025.csv", "Tabla 6 del artículo"),
        ("data/articulo/disimilitud.csv", "Figura 3 y sección 7.7 del artículo"),
        ("data/articulo/oaxaca_blinder_2022_2025.csv", "Tabla 7 del artículo (logit y lineal, con errores estándar bootstrap)"),
        ("data/articulo/corpus_articulo.json", "Texto del artículo en español e inglés, dividido en pasajes para el asistente"),
        ("data/departamental/indicadores_departamentales_*.csv", "Cálculo complementario por departamento con el protocolo auditado (no reportado en el artículo)"),
        ("data/geo/", "Geometría departamental local (MGN del DANE u otra fuente con código DANE)"),
    ], columns=["Archivo", "Origen"])
    estilos.tabla(traz, "T.1", "Trazabilidad de los datos")

    estilos.seccion("Auditoría", "Verificación automática de la aplicación",
                    "Generada por <code>python scripts/auditoria.py</code>: concordancia de cada cifra con el artículo, identidades contables, "
                    "propiedades del simulador, asistente, mapa, contraste de color y ejecución de todas las páginas.")
    ruta = DATOS / "auditoria" / "auditoria.json"
    if ruta.exists():
        aud = json.loads(ruta.read_text(encoding="utf-8"))
        res = pd.DataFrame(aud["verificaciones"])
        resumen = (res.assign(Superadas=res["estado"] == "Superada", Fallidas=res["estado"] == "Fallida", Pendientes=res["estado"] == "Pendiente")
                   .groupby("grupo", sort=False)[["Superadas", "Fallidas", "Pendientes"]].sum().reset_index())
        resumen.insert(1, "Verificaciones", res.groupby("grupo", sort=False).size().values)
        resumen = resumen.rename(columns={"grupo": "Grupo"})
        sup, pen = int((res["estado"] == "Superada").sum()), int((res["estado"] == "Pendiente").sum())
        estilos.fila_kpis([
            estilos.kpi("Verificaciones superadas", f"{sup} de {len(res)}", f"auditoría del {aud['fecha']}", acento=True),
            estilos.kpi("Fallidas", str(int((res["estado"] == "Fallida").sum())), "cifras, identidades, simulador, asistente, mapa, diseño y páginas"),
            estilos.kpi("Pendientes", str(pen), "acciones del usuario, como agregar la geometría de Colombia" if pen else "ninguna"),
        ])
        estilos.tabla(resumen, "T.2", "Resumen de la auditoría por grupo")
        with st.expander("Detalle de todas las verificaciones"):
            det = res.rename(columns={"grupo": "Grupo", "verificacion": "Verificación", "obtenido": "Obtenido", "esperado": "Esperado", "estado": "Estado"})
            estilos.tabla(det[["Grupo", "Verificación", "Obtenido", "Esperado", "Estado"]], None, destacar=lambda r: r["Estado"] != "Superada")
    else:
        estilos.aviso("Aún no se ha ejecutado la auditoría. Ejecute <code>python scripts/auditoria.py</code> desde la raíz del repositorio.")

    estilos.seccion("Cita", "Cómo citar el artículo")
    cita = re.sub(r"\*(.+?)\*", r"<i>\1</i>", contenido.CITA)
    st.markdown(f'<div class="tarjeta"><p>{cita}</p></div>', unsafe_allow_html=True)

"""Portada: hallazgos centrales, resumen accesible y recorrido de la aplicación."""
import streamlit as st

from src import contenido, estilos
from src.contexto import H, rango_el
from src.datos import fmt
from src.estilos import COLOMBIA, NARINO


def render() -> None:
    h = H()
    u = h["ultimo"]
    estilos.hero(contenido.INSTITUCION, contenido.TITULO + ": " + contenido.SUBTITULO.lower(),
                 "Un estudio de la holgura laboral que la tasa de desempleo no muestra, con microdatos de la GEIH del DANE.",
                 ["GEIH · DANE 2021–2025", "60 meses de microdatos", "3 enfoques metodológicos", "145 verificaciones de auditoría"])

    barras = lambda n, c: [("Nariño", n, fmt(n, 1, " %"), NARINO), ("Colombia", c, fmt(c, 1, " %"), COLOMBIA)]
    estilos.fila_kpis([
        estilos.kpi(f"Desocupación · LU1 · {u}", fmt(h["N_LU1"], 1, " %"), "Nariño está por debajo del país", barras=barras(h["N_LU1"], h["C_LU1"])),
        estilos.kpi(f"Subutilización · LU4 · {u}", fmt(h["N_LU4"], 1, " %"), "Nariño está por encima del país", acento=True,
                    barras=barras(h["N_LU4"], h["C_LU4"])),
        estilos.kpi(f"Latencia · {u}", fmt(h["N_Latencia"], 1, " %"), "de la subutilización no aparece en el desempleo",
                    barras=barras(h["N_Latencia"], h["C_Latencia"])),
        estilos.kpi("Brecha explicada por composición", fmt(h["obB_logit_exp_pct"], 1, " %"),
                    f"de los {fmt(h['obB_logit_dif'], 2)} puntos de diferencia en subocupación por horas (2022–2025)"),
    ])
    estilos.nota(f"<b>Fuente:</b> artículo, Tablas 4 y 7; GEIH-DANE, cálculos de los autores. LU4 y latencia con la cota amplia de la fuerza de trabajo potencial.")

    estilos.seccion("Resumen ejecutivo", "Lo esencial en cuatro ideas",
                    "Una lectura para personas no especializadas en economía laboral. Cada cifra se desarrolla en las páginas de resultados.")
    ideas = [
        ("La pregunta", "¿Mide bien la tasa de desempleo cuánta gente en Nariño necesita más trabajo? El estudio compara Nariño con el país "
                        "con la Gran Encuesta Integrada de Hogares (GEIH) del DANE entre 2021 y 2025."),
        ("Lo que se encontró", f"Nariño tiene menos desempleo que el país ({fmt(h['N_LU1'], 1, ' %')} frente a {fmt(h['C_LU1'], 1, ' %')} en {u}). "
                               "Al sumar a quienes trabajan menos horas de las que desean y a quienes quieren trabajar sin estar buscando, "
                               f"la subutilización de Nariño es mayor: {fmt(h['N_LU4'], 1, ' %')} frente a {fmt(h['C_LU4'], 1, ' %')}. "
                               "La brecha cambia de signo según el indicador."),
        ("Por qué importa", f"Entre {rango_el(h['lat_N'])} de las personas subutilizadas de Nariño no aparecen en la "
                            "tasa de desempleo (2022–2025). La mayoría trabaja, pero menos horas de las que desea: la holgura está dentro del "
                            "empleo y se concentra en la zona rural."),
        ("Qué la explica", f"Las diferencias de composición explican {fmt(h['obA_logit_exp_pct'], 1, ' %')} de la brecha de subutilización y "
                           f"{fmt(h['obB_logit_exp_pct'], 1, ' %')} de la de subocupación por horas. La mayor parte no se explica por las "
                           "características observadas, lo que define la agenda de investigación."),
    ]
    c1, c2 = st.columns(2, gap="medium")
    for i, (t, x) in enumerate(ideas):
        (c1 if i % 2 == 0 else c2).markdown(estilos.tarjeta(t, x, f"0{i + 1}"), unsafe_allow_html=True)

    c1, c2 = st.columns([3, 2], gap="large")
    with c1:
        estilos.seccion("Guía", "Cómo recorrer la aplicación", "Las páginas siguen la estructura argumentativa del artículo.")
        estilos.pasos(contenido.RECORRIDO)
    with c2:
        estilos.seccion("Idea central", "El hallazgo en una frase")
        st.markdown(estilos.tarjeta(
            "Menos desempleo no significa menos holgura",
            f"En Nariño, cerca de tres de cada cuatro personas subutilizadas no figuran en la tasa de desocupación. "
            f"Con LU1 el departamento está entre {fmt(abs(h['brecha_LU1'][1]), 2)} y {fmt(abs(h['brecha_LU1'][0]), 2)} puntos por debajo del país; "
            f"con LU4, entre {fmt(h['brecha_LU4_desde2022'][0], 2)} y {fmt(h['brecha_LU4_desde2022'][1], 2)} puntos por encima desde 2022.",
            "★", oscura=True), unsafe_allow_html=True)

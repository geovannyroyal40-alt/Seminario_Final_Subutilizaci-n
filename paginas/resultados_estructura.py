"""Resultados II · Enfoques 2 y 3: estructura de las poblaciones, descomposición de Oaxaca-Blinder y confrontación."""
import pandas as pd
import streamlit as st

from src import contenido, datos, estilos, graficos, simulador
from src.contexto import H
from src.datos import fmt
from src.estilos import ANCHO

GRAF = {"displayModeBar": False}


def render() -> None:
    h = H()
    ob = datos.oaxaca()
    dis = datos.disimilitud()
    estilos.titulo_pagina("Resultados II · Enfoques 2 y 3", "Estructura y explicación: en qué difiere Nariño y por qué",
                          "El índice de disimilitud localiza las dimensiones en que difieren las poblaciones; la descomposición de "
                          "Oaxaca-Blinder establece qué parte de la brecha se asocia con esas diferencias de composición. La página cierra "
                          "con la confrontación de los tres enfoques.")

    # Enfoque 2 ------------------------------------------------------------------------------------
    estilos.seccion("Enfoque 2 · Índice de disimilitud", "Las poblaciones se parecen en quién trabaja, no en dónde ni cómo",
                    "D = ½ Σ |a<sub>g</sub> − b<sub>g</sub>| compara la distribución de Nariño con la nacional: 0 indica distribuciones "
                    "idénticas y 1, disimilitud máxima (Duncan y Duncan, 1955).")
    c1, c2 = st.columns([3, 2], gap="large")
    oc = dis[dis["poblacion"] == "Ocupados"].set_index("variable")["D"]
    sih = dis[dis["poblacion"] == "Subocupados por horas"].set_index("variable")["D"]
    with c1:
        estilos.figura("II.1", "Disimilitud Nariño − Colombia por variable, periodo agregado 2021–2025",
                       "Ocupados y subocupados por horas.")
        st.plotly_chart(graficos.disimilitud(dis), config=GRAF, **ANCHO)
        estilos.nota("<b>Nota.</b> * Índices con celdas de menos de treinta casos en Nariño aun en el periodo agregado: valores indicativos. "
                     "Corresponde a la Figura 3b del artículo.")
    with c2:
        st.markdown(estilos.kpi("Ocupados · sexo y edad", f"{fmt(oc['Sexo'], 2)} · {fmt(oc['Edad'], 2)}",
                                "distribuciones casi idénticas"), unsafe_allow_html=True)
        st.markdown("")
        st.markdown(estilos.kpi("Ocupados · estructura laboral",
                                f"{fmt(min(oc['Posición ocupacional'], oc['Informalidad (pensión)'], oc['Rama de actividad']), 2)}–"
                                f"{fmt(max(oc['Posición ocupacional'], oc['Informalidad (pensión)'], oc['Rama de actividad']), 2)}",
                                "posición ocupacional, informalidad y rama", acento=True), unsafe_allow_html=True)
        st.markdown("")
        tot = dis[dis["poblacion"] == "Subutilizados (total)"]
        estilos.tabla(tot[["variable", "D"]].rename(columns={"variable": "Subutilizados (total), 2022–2025", "D": "D"}), None,
                      formatos={"D": lambda x: fmt(x, 2)})
        estilos.nota("<b>Nota.</b> Toda la población subutilizada; todas las celdas superan treinta casos en Nariño.")
    estilos.lectura(f"Entre los ocupados, la disimilitud es de {fmt(oc['Sexo'], 2)} en sexo y {fmt(oc['Edad'], 2)} en edad, mientras alcanza "
                    f"{fmt(oc['Rama de actividad'], 2)} en rama de actividad, {fmt(oc['Informalidad (pensión)'], 2)} en informalidad y "
                    f"{fmt(oc['Posición ocupacional'], 2)} en posición ocupacional. La escolaridad es la excepción entre las variables "
                    f"sociodemográficas ({fmt(oc['Escolaridad'], 2)}). Entre los subocupados por horas, la rama concentra la diferencia "
                    f"({fmt(sih['Rama de actividad'], 2)}), valor indicativo por el tamaño de las celdas. Las poblaciones no se distinguen por "
                    "quién trabaja, sino por dónde y en qué condiciones: resultado consistente con la hipótesis H2.")

    # Enfoque 3 ------------------------------------------------------------------------------------
    estilos.seccion("Enfoque 3 · Oaxaca-Blinder", "La composición explica menos del 40 % de la brecha",
                    "Descomposición para resultados binarios de la diferencia Nariño − resto del país, 2022–2025: un componente explicado por "
                    "diferencias en características observables y uno no explicado (Fairlie, 2005; Yun, 2004, 2005; Jann, 2008).")
    c1, c2 = st.columns(2, gap="medium")
    c1.markdown(estilos.tarjeta("Modelo A · Subutilización",
                                "Probabilidad de estar subutilizado en la fuerza de trabajo ampliada. Covariables: sexo, edad, escolaridad, zona y año.", "A"),
                unsafe_allow_html=True)
    c2.markdown(estilos.tarjeta("Modelo B · Subocupación por horas",
                                "Probabilidad de subocupación por horas entre los ocupados. Agrega rama de actividad, posición ocupacional e informalidad.", "B"),
                unsafe_allow_html=True)
    estilos.figura("II.2", "Partición de la brecha en componente explicado y no explicado", "Puntos porcentuales y porcentaje de la brecha; logit.")
    st.plotly_chart(graficos.particion(ob), config=GRAF, **ANCHO)

    t = ob.set_index(["modelo", "especificacion", "componente"])
    def celda(m, comp, dec=2):
        v, e = t.loc[(m, "logit", comp), "valor_pp"], t.loc[(m, "logit", comp), "ee_pp"]
        return f"{fmt(v, dec)} ({'<0,01' if e < 0.005 else fmt(e, 2)})"
    filas = [("Media Nariño (%)", "media_N"), ("Media resto del país (%)", "media_R"), ("Diferencia total (pp)", "diferencia"),
             ("Componente explicado (pp)", "explicado"), ("Componente no explicado (pp)", "no_explicado")]
    t7 = [(et, celda("A", c), celda("B", c)) for et, c in filas]
    t7.insert(4, ("Explicado (% de la diferencia)", fmt(h["obA_logit_exp_pct"], 1), fmt(h["obB_logit_exp_pct"], 1)))
    for v in ("SEXO", "EDAD_GRUPO", "ESCOLARIDAD", "ZONA", "ANIO", "RAMA", "POSICION", "INFORMAL"):
        a = celda("A", f"explicado_{v}") if ("A", "logit", f"explicado_{v}") in t.index else "No aplica"
        t7.append((f"Detalle: {simulador.ETIQUETAS[v].lower()}", a, celda("B", f"explicado_{v}")))
    t7 += [("Lineal: explicado / no explicado (pp)", f"{fmt(h['obA_MLP_exp'], 2)} / {fmt(h['obA_MLP_noexp'], 2)}",
            f"{fmt(h['obB_MLP_exp'], 2)} / {fmt(h['obB_MLP_noexp'], 2)}"),
           ("Lineal: explicado (% de la diferencia)", fmt(h["obA_MLP_exp_pct"], 1), fmt(h["obB_MLP_exp_pct"], 1))]
    estilos.tabla(pd.DataFrame(t7, columns=["Componente", "Modelo A · subutilización", "Modelo B · subocupación"]), "II.1",
                  "Descomposición de Oaxaca-Blinder, Nariño frente al resto del país, 2022–2025",
                  destacar=lambda r: r["Componente"].startswith("Explicado"))
    estilos.nota("<b>Nota.</b> Logit ponderado con el factor de expansión anualizado; detalle con las ponderaciones de Yun (2004) y la "
                 "normalización de Yun (2005); referencia: muestra conjunta con indicador de grupo. Entre paréntesis, errores estándar por "
                 "bootstrap de hogares con 50 réplicas, que no replican el diseño muestral. Corresponde a la Tabla 7 del artículo.")

    c1, c2 = st.columns([3, 2], gap="large")
    with c1:
        modelo = st.radio("Detalle del componente explicado", ["B", "A"], horizontal=True, format_func=lambda m: simulador.MODELOS[m])
        base = simulador.base_desde_tabla(ob, modelo)
        estilos.figura("II.3", "Contribución de cada variable al componente explicado", simulador.MODELOS[modelo])
        st.plotly_chart(graficos.oaxaca_detalle(simulador.elasticidades(base)), config=GRAF, **ANCHO)
    with c2:
        estilos.figura("II.4", "Robustez a la forma funcional", "Porcentaje de la brecha explicado: logit frente a modelo lineal.")
        st.plotly_chart(graficos.robustez(ob), config=GRAF, **ANCHO)
    estilos.lectura(
        f"En el modelo A, la probabilidad de estar subutilizado es {fmt(h['obA_logit_N'], 2, ' %')} en Nariño y {fmt(h['obA_logit_R'], 2, ' %')} en el "
        f"resto del país: una diferencia de {fmt(h['obA_logit_dif'], 2)} puntos, de la cual las características observables explican "
        f"{fmt(h['obA_logit_exp'], 2)} ({fmt(h['obA_logit_exp_pct'], 1, ' %')}), sobre todo escolaridad ({fmt(h['obA_ESCOLARIDAD'], 2)}), sexo "
        f"({fmt(h['obA_SEXO'], 2)}) y edad ({fmt(h['obA_EDAD_GRUPO'], 2)}). En el modelo B la diferencia es de {fmt(h['obB_logit_dif'], 2)} puntos "
        f"y la parte explicada, {fmt(h['obB_logit_exp'], 2)} ({fmt(h['obB_logit_exp_pct'], 1, ' %')}), concentrada en informalidad "
        f"({fmt(h['obB_INFORMAL'], 2)}) y posición ocupacional ({fmt(h['obB_POSICION'], 2)}); la rama de actividad aporta {fmt(h['obB_RAMA'], 2)}. "
        f"La especificación lineal reproduce la partición ({fmt(h['obA_MLP_exp_pct'], 1, ' %')} y {fmt(h['obB_MLP_exp_pct'], 1, ' %')}). "
        "Con ambos modelos la composición explica menos del 40 % de la brecha: resultado consistente con la hipótesis H3.")

    # Confrontación --------------------------------------------------------------------------------
    estilos.seccion("Confrontación", "Tres enfoques, tres preguntas sobre la misma brecha",
                    "Cada enfoque aporta una pieza distinta; ninguno sustituye a los otros.")
    conf = pd.DataFrame(contenido.CONFRONTACION, columns=["Criterio", "Indicadores LU1–LU4", "Índice de disimilitud", "Oaxaca-Blinder"])
    estilos.tabla(conf, "II.2", "Confrontación de los tres enfoques metodológicos")
    estilos.nota("<b>Nota.</b> Corresponde a la Tabla 2 del artículo.")
    cols = st.columns(3, gap="medium")
    aportes = [
        ("Lo que mide el Enfoque 1", "La medición convencional y la compuesta producen ordenamientos opuestos para el mismo territorio: el margen que "
                                     "el indicador oficial omite concentra cerca de tres de cada cuatro personas subutilizadas en Nariño."),
        ("Lo que localiza el Enfoque 2", "La diferencia está en la estructura laboral —rama, informalidad, posición— y no en la composición "
                                        "sociodemográfica. Por ser univariado, no separa variables correlacionadas."),
        ("Lo que establece el Enfoque 3", "Con las demás características constantes, la rama no contribuye a la brecha de subocupación: la informalidad "
                                         "y la posición ocupacional sí. La mayor parte de la brecha queda sin explicar por la composición."),
    ]
    for col, (tt, tx) in zip(cols, aportes):
        col.markdown(estilos.tarjeta(tt, tx), unsafe_allow_html=True)
    st.download_button("Descargar descomposición (CSV)", ob.to_csv(index=False).encode("utf-8"), "oaxaca_blinder_2022_2025.csv", "text/csv")

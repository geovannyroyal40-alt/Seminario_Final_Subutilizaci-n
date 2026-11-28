"""Resultados I · Enfoque 1: medición de la subutilización, latencia y brecha (secciones 7.1 a 7.6 del artículo)."""
import streamlit as st

from src import datos, estilos, graficos
from src.contexto import H, rango, rango_abs, rango_el
from src.datos import fmt, fmt_signo
from src.estilos import ANCHO

GRAF = {"displayModeBar": False}


def render() -> None:
    h = H()
    ind = datos.indicadores()
    u = h["ultimo"]
    estilos.titulo_pagina("Resultados I · Enfoque 1", "Medición: cuánta subutilización existe y cuánta no se ve",
                          "La gradación LU1–LU4 de la OIT (2013) añade, paso a paso, el subempleo por horas y la fuerza de trabajo potencial a "
                          "la desocupación. Esta página valida la medición, compara Nariño con el país y examina qué tan robusto es el resultado.")

    # 1. Validación ---------------------------------------------------------------------------------
    estilos.seccion("1 · Validación externa", "La medición reproduce las cifras oficiales",
                    "Antes de interpretar los indicadores amplios, LU1 se contrasta con la tasa de desocupación anual publicada por el DANE.")
    val = datos.validacion()
    v = val.assign(diferencia=val["valor_articulo"] - val["valor_dane"]).rename(columns={
        "territorio": "Territorio", "anio": "Año", "indicador": "Indicador", "valor_articulo": "Artículo (%)", "valor_dane": "DANE (%)",
        "diferencia": "Diferencia (pp)"})
    c1, c2 = st.columns([3, 2], gap="large")
    with c1:
        estilos.tabla(v, "I.1", "Indicadores del artículo frente a las cifras anuales del DANE",
                      formatos={"Artículo (%)": lambda x: fmt(x, 2), "DANE (%)": lambda x: fmt(x, 1), "Diferencia (pp)": lambda x: fmt_signo(x, 2)})
        estilos.nota("<b>Nota.</b> DANE (2025), mercado laboral por departamentos. 2021 no se contrasta por el cambio de marco muestral. "
                     "Corresponde a la sección 7.1 del artículo.")
    with c2:
        st.markdown(estilos.kpi("Desviación máxima en LU1", fmt(h["dane_desv_max"], 2, " pp"),
                                f"en {h['dane_casos']} casos contrastables; tolerancia fijada: 0,3 pp"), unsafe_allow_html=True)
        estilos.lectura("La coincidencia con las cifras oficiales respalda que las diferencias entre LU1 y los indicadores amplios "
                        "provienen de los componentes añadidos y no de errores en la construcción de las variables.")

    # 2. Magnitud ----------------------------------------------------------------------------------
    estilos.seccion("2 · Magnitud", "Cuatro indicadores, dos ordenamientos",
                    "La desocupación de Nariño es menor que la nacional, pero el orden se invierte a medida que la medida se amplía.")
    estilos.figura("I.1", "Indicadores LU1 a LU4, Nariño y Colombia, 2021–2025", "Porcentaje; la franja gris marca 2021 (marco muestral anterior).")
    titulos = {"LU1": "LU1 · Tasa de desocupación", "LU2": "LU2 · + subempleo por horas",
               "LU3": "LU3 · + fuerza de trabajo potencial", "LU4": "LU4 · Medida compuesta"}
    for fila in (("LU1", "LU2"), ("LU3", "LU4")):
        cols = st.columns(2, gap="medium")
        for col, k in zip(cols, fila):
            col.plotly_chart(graficos.serie(ind, k, titulos[k]), config=GRAF, **ANCHO)
    estilos.nota("<b>Nota.</b> LU3 y LU4 con la definición amplia de fuerza de trabajo potencial. Rojo: Nariño; azul: Colombia. "
                 "Fuente: Tabla 4 del artículo.")
    estilos.lectura(f"En {u}, LU1 es {fmt(h['N_LU1'], 1, ' %')} en Nariño y {fmt(h['C_LU1'], 1, ' %')} en el país; LU2, "
                    f"{fmt(h['N_LU2'], 1, ' %')} frente a {fmt(h['C_LU2'], 1, ' %')}; LU4, {fmt(h['N_LU4'], 1, ' %')} frente a "
                    f"{fmt(h['C_LU4'], 1, ' %')}. En términos absolutos, {fmt(h['N_sub'], 0)} personas estaban subutilizadas en Nariño, "
                    f"sobre una población en edad de trabajar de {fmt(h['N_PET'], 0)}.")
    tabla4 = ind[["territorio", "anio", "TGP", "TO", "LU1", "LU2", "LU3", "LU4", "Latencia", "n_muestral"]].rename(
        columns={"territorio": "Territorio", "anio": "Año", "n_muestral": "n muestral"})
    estilos.tabla(tabla4, "I.2", "Indicadores de subutilización de la fuerza de trabajo, Nariño y Colombia, 2021–2025",
                  formatos={**{c: (lambda x: fmt(x, 2)) for c in ["TGP", "TO", "LU1", "LU2", "LU3", "LU4", "Latencia"]},
                            "n muestral": lambda x: fmt(x, 0)}, grupo="Territorio", destacar=lambda r: r["Año"] == u)
    estilos.nota("<b>Nota.</b> Porcentajes. TGP: tasa global de participación; TO: tasa de ocupación; latencia = (SIH + FTP) / (D + SIH + FTP). "
                 "n muestral: registros sin expandir clasificados como subutilizados. 2021 no es estrictamente comparable con 2022–2025. "
                 "Corresponde a la Tabla 4 del artículo.")
    st.download_button("Descargar indicadores (CSV)", ind.to_csv(index=False).encode("utf-8"), "indicadores_narino_colombia.csv", "text/csv")

    # 3. Brecha y latencia -------------------------------------------------------------------------
    estilos.seccion("3 · Brecha y latencia", "La brecha cambia de signo según el indicador",
                    "La latencia mide qué parte de la población subutilizada no aparece en la tasa de desocupación.")
    k1, k2, k3 = st.columns(3, gap="medium")
    k1.markdown(estilos.kpi("Latencia en Nariño · 2022–2025", f"{round(h['lat_N'][0])}–{round(h['lat_N'][1])} %",
                            f"en el país: {round(h['lat_C'][0])}–{round(h['lat_C'][1])} %", acento=True), unsafe_allow_html=True)
    k2.markdown(estilos.kpi("Subutilizados no registrados por cada desocupado", f"{fmt(h['razon_N'][0], 2)}–{fmt(h['razon_N'][1], 2)}",
                            f"Nariño · en el país: {fmt(h['razon_C'][0], 2)}–{fmt(h['razon_C'][1], 2)} (razón L / (1 − L))"), unsafe_allow_html=True)
    k3.markdown(estilos.kpi("Brecha de LU4 desde 2022", f"+{fmt(h['brecha_LU4_desde2022'][0], 1)} a +{fmt(h['brecha_LU4_desde2022'][1], 1)}",
                            f"puntos porcentuales; máximo en {h['brecha_LU4_max_anio']}"), unsafe_allow_html=True)
    estilos.figura("I.2", "Brecha Nariño − Colombia por indicador, 2021–2025", "Puntos porcentuales; valores positivos: Nariño por encima del país.")
    st.plotly_chart(graficos.brechas(h["tabla_brechas"]), config=GRAF, **ANCHO)
    tb = h["tabla_brechas"].rename(columns={"anio": "Año", "LU4-LU1 N": "LU4 − LU1 Nariño", "LU4-LU1 C": "LU4 − LU1 Colombia"})
    estilos.tabla(tb, "I.3", "Brecha Nariño − Colombia por indicador y diferencia LU4 − LU1",
                  formatos={c: (lambda x: fmt_signo(x, 2)) for c in ["LU1", "LU2", "LU3", "LU4", "Latencia"]} |
                  {c: (lambda x: fmt(x, 2)) for c in ["LU4 − LU1 Nariño", "LU4 − LU1 Colombia"]})
    estilos.nota("<b>Nota.</b> Puntos porcentuales. LU1 a latencia: diferencia Nariño − Colombia; últimas columnas: diferencia LU4 − LU1 dentro de cada "
                 "territorio. Cálculo por diferencia simple de la Tabla I.2. Corresponde a la Tabla 5 del artículo.")
    estilos.lectura(f"La brecha de LU1 es negativa en los cinco años (entre {rango_abs(h['brecha_LU1'])} puntos); la de LU4 es positiva desde 2022 "
                    f"(entre {rango(h['brecha_LU4_desde2022'], 2, '', signo=True)} puntos). La brecha de LU3 permanece negativa en todo el periodo, "
                    "mientras la de LU2 se vuelve positiva desde 2022: la inversión del signo proviene del subempleo por horas y no de la fuerza "
                    "de trabajo potencial. El resultado es consistente con la hipótesis H1.")

    # 4. Sensibilidad -------------------------------------------------------------------------------
    estilos.seccion("4 · Robustez", "Sensibilidad a la definición de la fuerza de trabajo potencial",
                    "El cuestionario de la GEIH no permite aplicar el criterio completo de la OIT; por eso la fuerza de trabajo potencial se acota "
                    "entre una cota estricta (buscó y no está disponible) y una amplia (además, desea trabajar sin haber buscado).")
    c1, c2 = st.columns([3, 2], gap="large")
    with c1:
        estilos.figura("I.3", "LU4 con la cota estricta y la cota amplia, 2022–2025", "Porcentaje; cada segmento une las dos cotas de un territorio.")
        st.plotly_chart(graficos.sensibilidad(ind), config=GRAF, **ANCHO)
        estilos.nota("<b>Nota.</b> Marcador hueco: cota amplia; marcador relleno: cota estricta. Fuente: base auditada 2022–2025.")
    with c2:
        st.markdown(estilos.kpi(f"LU4 en Nariño · {u}", f"{fmt(h['N_LU4_est'], 1)}–{fmt(h['N_LU4'], 1)} %",
                                f"en el país: {fmt(h['C_LU4_est'], 1)}–{fmt(h['C_LU4'], 1)} %", acento=True), unsafe_allow_html=True)
        st.markdown("")
        st.markdown(estilos.kpi(f"Latencia en Nariño · {u}", f"{fmt(h['N_Lat_est'], 0)}–{fmt(h['N_Latencia'], 0)} %",
                                f"en el país: {fmt(h['C_Lat_est'], 0)}–{fmt(h['C_Latencia'], 0)} %"), unsafe_allow_html=True)
        estilos.lectura("Bajo ambas cotas, el LU4 de Nariño supera al nacional en todos los años desde 2022. El signo de la brecha no depende de "
                        "la definición; su magnitud sí. La cota estricta descansa en muestras reducidas en el departamento y debe leerse como límite inferior.")

    # 5. Composición -------------------------------------------------------------------------------
    estilos.seccion("5 · Composición", "Una subutilización que ocurre dentro del empleo",
                    "Qué peso tiene cada componente —desocupados, subocupados por horas y fuerza de trabajo potencial— en cada territorio.")
    estilos.figura("I.4", "Composición de la población subutilizada, 2021–2025", "Porcentaje de la población subutilizada de cada territorio.")
    st.plotly_chart(graficos.composicion(ind), config=GRAF, **ANCHO)
    estilos.nota("<b>Nota.</b> 2022–2025: base auditada; 2021: calculado a partir de la Tabla 4 (participación de D = 100 − latencia; "
                 "participación de SIH = participación de D × (LU2 − LU1) / LU1).")
    estilos.lectura(f"Entre 2022 y 2025, en Colombia los desocupados concentran entre {rango_el(h['comp_C_D'])} de la "
                    f"población subutilizada y el subempleo por horas entre {rango_el(h['comp_C_SIH'])}. En Nariño la "
                    f"proporción se invierte: el subempleo por horas representa entre {rango_el(h['comp_N_SIH'])} y los "
                    f"desocupados entre {rango_el(h['comp_N_D'])}. La fuerza de trabajo potencial aporta una fracción "
                    f"similar en ambos territorios, entre {rango_el(h['comp_FTP'])}.")

    # 6. Zona y sexo -------------------------------------------------------------------------------
    estilos.seccion("6 · Heterogeneidad", "Zona rural y mujeres: donde la brecha se concentra",
                    "Promedio simple de los valores anuales 2022–2025; se excluye 2021 por el cambio de marco muestral.")
    zs = datos.zona_sexo()
    var = st.segmented_control("Indicador", ["LU4", "LU1", "Latencia", "TGP", "TO"], default="LU4") if hasattr(st, "segmented_control") \
        else st.radio("Indicador", ["LU4", "LU1", "Latencia", "TGP", "TO"], horizontal=True)
    var = var or "LU4"
    estilos.figura("I.5", f"{var} por zona y sexo, Nariño y Colombia, promedio 2022–2025", "Porcentaje.")
    st.plotly_chart(graficos.zona_sexo(zs, var), config=GRAF, **ANCHO)
    t6 = zs.drop(columns="dimension").rename(columns={"categoria": "Desagregación", "territorio": "Territorio"})
    estilos.tabla(t6, "I.4", "Subutilización por zona y sexo, promedio anual 2022–2025",
                  formatos={c: (lambda x: fmt(x, 1)) for c in ["TGP", "TO", "LU1", "LU4", "Latencia"]}, grupo="Desagregación",
                  destacar=lambda r: r["Territorio"] == "Nariño")
    estilos.nota("<b>Nota.</b> Porcentajes. LU4 con la definición amplia de fuerza de trabajo potencial. Todas las celdas superan treinta casos "
                 "muestrales. Corresponde a la Tabla 6 del artículo.")
    estilos.lectura(f"En los centros poblados y el rural disperso de Nariño la desocupación promedia {fmt(h['rur_N_LU1'], 1, ' %')} —frente a "
                    f"{fmt(h['rur_C_LU1'], 1, ' %')} en la zona rural del país—, pero LU4 alcanza {fmt(h['rur_N_LU4'], 1, ' %')} y la latencia "
                    f"{fmt(h['rur_N_Latencia'], 1, ' %')}: casi nueve de cada diez personas subutilizadas no aparecen en el indicador oficial. "
                    f"En la cabecera, la latencia es {fmt(h['cab_N_Latencia'], 1, ' %')}. Las mujeres de Nariño registran un LU4 de "
                    f"{fmt(h['muj_N_LU4'], 1, ' %')}, {fmt(h['muj_menos_hom_LU4_N'], 1)} puntos por encima de los hombres y "
                    f"{fmt(h['muj_N_menos_C_LU4'], 1)} puntos por encima de las mujeres del país.")

    # Síntesis -------------------------------------------------------------------------------------
    estilos.seccion("Síntesis", "Lo que establece el Enfoque 1")
    st.markdown('<div class="tarjeta sintesis"><ul>'
                "<li>La medición replica las cifras oficiales del DANE; las diferencias entre indicadores no son errores de medición.</li>"
                "<li>Con LU1 Nariño está por debajo del país; con LU4, por encima desde 2022: <b>la brecha cambia de signo</b>.</li>"
                "<li>El cambio proviene del subempleo por horas y se mantiene bajo las dos cotas de la fuerza de trabajo potencial.</li>"
                "<li>La holgura del departamento es intraocupacional y se concentra en la zona rural y en las mujeres.</li>"
                "</ul></div>", unsafe_allow_html=True)

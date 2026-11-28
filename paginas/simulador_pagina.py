"""Econometría planeativa: elasticidades de cierre, escenario y trayectoria impulso-respuesta."""
import streamlit as st

from src import datos, estilos, graficos, simulador
from src.datos import fmt, fmt_signo
from src.estilos import ANCHO

GRAF = {"displayModeBar": False}


def render() -> None:
    estilos.titulo_pagina("Herramientas · Escenarios", "Econometría planeativa",
                          "¿Qué pasaría con la subocupación en Nariño si su estructura laboral se pareciera más a la del resto del país? "
                          "Este módulo traduce la descomposición de Oaxaca-Blinder del artículo en escenarios acotados y didácticos.")
    estilos.aviso("<b>Ejercicio planeativo, no una nueva regresión.</b> El simulador parte de las contribuciones por variable de la Tabla 7 del "
                  "artículo. Cerrar una fracción <i>s</i> de la diferencia de composición en una variable cambia la probabilidad de Nariño en "
                  "−<i>s</i>·E<sub>k</sub> (aproximación lineal). Las fracciones están acotadas entre 0 y 100 %, de modo que el efecto nunca supera "
                  "el componente explicado. La vida media del ajuste y el traspaso de la inversión son <b>supuestos del usuario</b>: el artículo no los estima.")

    modelo = st.radio("Variable laboral de interés", ["B", "A"], horizontal=True, format_func=lambda m: simulador.MODELOS[m])
    base = simulador.base_desde_tabla(datos.oaxaca(), modelo)
    el = simulador.elasticidades(base)

    estilos.seccion("Paso 1", "Elasticidades de cierre derivadas del artículo",
                    "Cuánto cambiaría la probabilidad de Nariño si su composición en cada variable igualara a la del resto del país.")
    c1, c2 = st.columns([3, 2], gap="large")
    with c1:
        estilos.figura("S.1", "Efecto del cierre total de cada brecha de composición", simulador.MODELOS[modelo])
        st.plotly_chart(graficos.elasticidades(el), config=GRAF, **ANCHO)
    with c2:
        vista = el[["variable", "efecto_cierre_total_pp", "elasticidad_cierre", "significativa_95"]].rename(columns={
            "variable": "Variable", "efecto_cierre_total_pp": "Cierre total (pp)", "elasticidad_cierre": "Elasticidad",
            "significativa_95": "≠ 0 al 95 %"})
        estilos.tabla(vista, "S.1", "Elasticidades de cierre",
                      formatos={"Cierre total (pp)": lambda v: fmt_signo(v, 2), "Elasticidad": lambda v: fmt_signo(100 * v, 1, " %"),
                                "≠ 0 al 95 %": lambda v: "Sí" if v else "No"})
        estilos.nota(f"<b>Nota.</b> Elasticidad = −E<sub>k</sub> / P<sub>Nariño</sub>, con P<sub>Nariño</sub> = {fmt(base.p_narino, 2, ' %')}: "
                     "cambio proporcional de la probabilidad de Nariño ante el cierre total de la brecha de composición.")

    estilos.seccion("Paso 2", "Construya un escenario", "Mueva los controles: todas las respuestas están acotadas y normalizadas.")
    c1, c2 = st.columns(2, gap="large")
    cierres = {}
    with c1:
        st.markdown("**Cierre directo de brechas de composición**")
        candidatas = ["INFORMAL", "POSICION", "ESCOLARIDAD", "ZONA"] if modelo == "B" else ["ESCOLARIDAD", "SEXO", "EDAD_GRUPO", "ZONA"]
        for v in candidatas:
            cierres[v] = st.slider(simulador.ETIQUETAS[v], 0, 100, 0, 5, format="%d %%", key=f"s_{modelo}_{v}") / 100
    with c2:
        st.markdown("**Canal ilustrativo de inversión → informalidad**")
        usar_inv = st.toggle("Activar el canal de inversión", value=False, disabled=(modelo != "B"),
                             help="Solo en el modelo B, que incluye la informalidad.")
        inversion = st.slider("Aumento de la inversión (%)", 0, int(simulador.LIMITE_INVERSION), 10, 1, disabled=not usar_inv)
        traspaso = st.slider("Traspaso supuesto: puntos de cierre de la brecha de informalidad por cada 1 % de inversión",
                             0.0, simulador.LIMITE_TRASPASO, 0.5, 0.1, disabled=not usar_inv)
        estilos.nota("Parámetro ilustrativo elegido por el usuario; el artículo no estima el efecto de la inversión sobre la informalidad.")
        if usar_inv and modelo == "B":
            extra = simulador.cierre_por_inversion(inversion, traspaso)
            cierres["INFORMAL"] = min(1.0, cierres.get("INFORMAL", 0) + extra)
            estilos.nota(f"Cierre implícito por inversión: <b>{fmt(100 * extra, 1, ' %')}</b> · total aplicado a la informalidad: "
                         f"<b>{fmt(100 * cierres['INFORMAL'], 1, ' %')}</b> (máximo 100 %).")
        st.markdown("**Dinámica supuesta**")
        vida = st.slider("Vida media del ajuste (años)", 0.5, 10.0, 3.0, 0.5)
        tipo = st.radio("Tipo de choque", ["permanente", "transitorio"], horizontal=True)

    r = simulador.efecto_largo_plazo(base, cierres)
    estilos.seccion("Paso 3", "Resultado del escenario")
    estilos.fila_kpis([
        estilos.kpi("Probabilidad inicial · Nariño", fmt(r["p_inicial"], 2, " %"), simulador.MODELOS[modelo].split(" · ")[1].lower()),
        estilos.kpi("Efecto de largo plazo", fmt_signo(r["delta_pp"], 2, " pp"), f"IC 95 %: {fmt(r['inf_pp'], 2)} a {fmt(r['sup_pp'], 2)} pp", acento=True),
        estilos.kpi("Probabilidad resultante", fmt(r["p_final"], 2, " %"), f"cambio relativo {fmt_signo(100 * r['cambio_relativo'], 1, ' %')}"),
        estilos.kpi("Brecha con el resto del país", fmt(r["brecha_final"], 2, " pp"), f"inicial: {fmt(r['brecha_inicial'], 2, ' pp')}"),
    ])
    tr = simulador.trayectoria(r["delta_pp"], vida, 10, tipo)
    estilos.figura("S.2", "Trayectoria tipo impulso-respuesta", f"Choque {tipo}; vida media supuesta de {fmt(vida, 1)} años; respuesta normalizada.")
    st.plotly_chart(graficos.trayectoria(tr, r["delta_pp"], r["inf_pp"], r["sup_pp"]), config=GRAF, **ANCHO)
    if abs(r["delta_pp"]) < 1e-9:
        estilos.lectura("Sin cierre de brechas el escenario coincide con la situación observada. Mueva los controles del paso 2 para construir un escenario.")
    else:
        mitad = tr.loc[tr["porcentaje_del_efecto"].abs() >= 49.999, "periodo"]
        estilos.lectura(
            f"El escenario cambia la probabilidad de Nariño en {fmt_signo(r['delta_pp'], 2)} puntos a largo plazo, "
            f"{fmt(abs(r['cierre_brecha_pct']), 1, ' %')} de la brecha observada de {fmt(base.diferencia, 2)} puntos. "
            + (f"Con la vida media supuesta, la mitad del efecto se alcanza en el año {int(mitad.iloc[0])}. " if tipo == "permanente" and len(mitad) else "")
            + f"Aun con el cierre total de todas las brechas de composición, el componente no explicado ({fmt(datos.ob(modelo, 'no_explicado'), 2)} pp) "
            "permanece: la composición no agota la diferencia.")
    estilos.nota("<b>Nota.</b> La banda refleja ±1,96 errores estándar bootstrap de las contribuciones usadas, sin covarianzas: la incertidumbre de las "
                 "estimaciones del artículo, no la de los supuestos de dinámica ni de inversión.")

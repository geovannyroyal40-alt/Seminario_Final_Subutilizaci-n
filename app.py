"""Subutilización de la fuerza de trabajo en Nariño y Colombia (2021–2025) · Aplicación de resultados.

Ejecutar:  streamlit run app.py

La aplicación presenta, visualiza y explica los resultados del artículo; no reestima modelos. Las cifras
vienen de `data/articulo/` (Tablas 4 a 7 y base auditada) y `data/departamental/` (cálculo complementario).
"""
from __future__ import annotations

import pandas as pd
import streamlit as st

from src import asistente, contenido, datos, estilos, geodatos, graficos, mapas, simulador
from src.datos import fmt, fmt_signo

st.set_page_config(page_title="Subutilización laboral · Nariño y Colombia", page_icon="📊", layout="wide",
                   initial_sidebar_state="expanded")
estilos.aplicar()

IND = datos.indicadores()
OB = datos.oaxaca()
ULTIMO = int(IND["anio"].max())

SECCIONES = ["Inicio y equipo", "Resultados clave", "Mapa territorial", "Econometría planeativa",
             "Asistente investigativo", "Metodología y trazabilidad"]


def descargar(df: pd.DataFrame, nombre: str, etiqueta: str = "Descargar datos (CSV)") -> None:
    st.download_button(etiqueta, df.to_csv(index=False).encode("utf-8"), file_name=nombre, mime="text/csv")


# ------------------------------------------------------------------------------------------------
# Barra lateral
# ------------------------------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## Navegación")
    seccion = st.radio("Sección", SECCIONES, label_visibility="collapsed")
    st.markdown("---")
    st.markdown(f"**{contenido.SEMINARIO}**  \nUniversidad de Nariño  \nAsesor: {contenido.ASESOR}")
    st.caption("Fuente de datos: Gran Encuesta Integrada de Hogares (GEIH), DANE. Cálculos de los autores.")

st.markdown(f"""<div class="encabezado"><div class="sup">{contenido.INSTITUCION}</div>
<h1>{contenido.TITULO}</h1><div class="sub">{contenido.SUBTITULO}</div></div>""", unsafe_allow_html=True)


# ------------------------------------------------------------------------------------------------
# 1. Inicio y equipo
# ------------------------------------------------------------------------------------------------
def inicio() -> None:
    n_lu1, c_lu1 = datos.valor(IND, "Nariño", ULTIMO, "LU1"), datos.valor(IND, "Colombia", ULTIMO, "LU1")
    n_lu4, c_lu4 = datos.valor(IND, "Nariño", ULTIMO, "LU4"), datos.valor(IND, "Colombia", ULTIMO, "LU4")
    n_lat = datos.valor(IND, "Nariño", ULTIMO, "Latencia")
    expl_b = 100 * datos.ob("B", "explicado") / datos.ob("B", "diferencia")
    cols = st.columns(4)
    tarjetas = [
        estilos.kpi(f"Desocupación (LU1) · {ULTIMO}", fmt(n_lu1, 1, " %"), f"Nariño · Colombia: {fmt(c_lu1, 1, ' %')}"),
        estilos.kpi(f"Subutilización (LU4) · {ULTIMO}", fmt(n_lu4, 1, " %"), f"Nariño · Colombia: {fmt(c_lu4, 1, ' %')}", rojo=True),
        estilos.kpi(f"Latencia en Nariño · {ULTIMO}", fmt(n_lat, 1, " %"), "de la subutilización no aparece en LU1"),
        estilos.kpi("Brecha de subocupación explicada", fmt(expl_b, 1, " %"), "por composición observable (2022–2025)"),
    ]
    for c, t in zip(cols, tarjetas):
        c.markdown(t, unsafe_allow_html=True)
    estilos.nota(contenido.KPI_NOTA)

    st.markdown("### Resumen ejecutivo")
    c1, c2 = st.columns(2)
    for i, (tit, txt) in enumerate(contenido.RESUMEN_ACCESIBLE):
        (c1 if i % 2 == 0 else c2).markdown(f'<div class="tarjeta"><h4>{tit}</h4><p>{txt}</p></div>', unsafe_allow_html=True)

    st.markdown("### Equipo investigador")
    c1, c2 = st.columns([3, 2])
    with c1:
        for p in contenido.EQUIPO:
            st.markdown(f'<div class="persona"><div class="n">{p["nombre"]}</div><div class="r">{p["rol"]}</div>'
                        f'<div class="x">{p["detalle"]} · ORCID <a href="https://orcid.org/{p["orcid"]}" target="_blank">{p["orcid"]}</a></div></div>',
                        unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="tarjeta"><h4>Tres enfoques confrontados</h4>' +
                    "".join(f"<p style='margin-bottom:.5rem'><b>{k}.</b> {v}</p>" for k, v in contenido.ENFOQUES.items()) +
                    "</div>", unsafe_allow_html=True)

    st.markdown("### Alineación con la rúbrica de evaluación")
    rub = pd.DataFrame(contenido.RUBRICA, columns=["Criterio", "Peso", "Cómo lo atiende el proyecto", "Dónde verlo en la app"])
    st.dataframe(rub, hide_index=True, **estilos.ANCHO)


# ------------------------------------------------------------------------------------------------
# 2. Resultados clave
# ------------------------------------------------------------------------------------------------
def resultados() -> None:
    t1, t2, t3 = st.tabs(["Enfoque 1 · LU1–LU4 y latencia", "Enfoque 2 · Disimilitud", "Enfoque 3 · Oaxaca-Blinder"])

    with t1:
        st.markdown("#### Indicadores de subutilización, Nariño y Colombia")
        clave = st.selectbox("Indicador", ["LU1", "LU2", "LU3", "LU4", "Latencia", "TGP", "TO"], index=3,
                             format_func=lambda k: datos.INDICADORES[k])
        st.plotly_chart(graficos.series(IND, clave, f"{clave} (%)"), **estilos.ANCHO)
        estilos.lectura("Con LU1 Nariño se ubica por debajo del país en los cinco años (entre −2,86 y −5,54 puntos); con LU4 lo supera "
                        "desde 2022 (entre +2,83 y +6,33 puntos). Las barras muestran que LU3 sigue negativo: la inversión del signo "
                        "proviene del subempleo por horas, no de la fuerza de trabajo potencial.")
        st.plotly_chart(graficos.brechas(IND), **estilos.ANCHO)
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("#### Sensibilidad: cota estricta y amplia de LU4")
            st.plotly_chart(graficos.sensibilidad(IND), **estilos.ANCHO)
            estilos.lectura("En 2025 LU4 está entre 18,5 % y 23,4 % en Nariño y entre 14,6 % y 19,2 % en Colombia. Bajo ambas cotas Nariño "
                            "supera al país desde 2022: el signo de la brecha no depende de la definición; la magnitud sí.")
        with c2:
            st.markdown("#### Composición de la población subutilizada")
            st.plotly_chart(graficos.composicion(IND), **estilos.ANCHO)
            estilos.lectura("En Nariño el subempleo por horas reúne entre el 47 % y el 52 % de la subutilización desde 2022; en el país, "
                            "los desocupados son el grupo principal. La holgura del departamento está dentro del empleo.")
        st.markdown("#### Heterogeneidad por zona y sexo (promedio 2022–2025)")
        zs = datos.zona_sexo()
        var = st.radio("Variable", ["LU4", "LU1", "Latencia", "TGP", "TO"], horizontal=True)
        st.plotly_chart(graficos.zona_sexo(zs, var), **estilos.ANCHO)
        estilos.lectura("En la zona rural de Nariño la desocupación es de 3,3 % pero la latencia alcanza 86,6 %: casi nueve de cada diez "
                        "personas subutilizadas no aparecen en el indicador oficial. Las mujeres del departamento registran un LU4 de 32,5 %, "
                        "14,2 puntos por encima de los hombres.")
        descargar(IND, "indicadores_narino_colombia.csv")

    with t2:
        st.markdown("#### ¿En qué se diferencian las poblaciones de Nariño y del país?")
        st.plotly_chart(graficos.disimilitud(datos.disimilitud()), **estilos.ANCHO)
        estilos.lectura("Entre los ocupados, la distribución por sexo (0,03) y edad (0,06) es casi idéntica; las diferencias están en rama de "
                        "actividad (0,28), informalidad (0,26) y posición ocupacional (0,23). Las poblaciones no se distinguen por quién "
                        "trabaja, sino por dónde y en qué condiciones.")
        estilos.nota("* Índices con celdas de menos de treinta casos en Nariño aun en el periodo agregado: valores indicativos. "
                     "Para toda la población subutilizada (2022–2025): sexo 0,03; edad 0,02; escolaridad 0,14.")
        descargar(datos.disimilitud(), "disimilitud.csv")

    with t3:
        st.markdown("#### ¿Cuánto de la brecha se explica por composición?")
        c1, c2 = st.columns([2, 3])
        with c1:
            st.plotly_chart(graficos.particion(OB), **estilos.ANCHO)
        with c2:
            modelo = st.radio("Modelo", ["B", "A"], horizontal=True, format_func=lambda m: simulador.MODELOS[m])
            base = simulador.base_desde_tabla(OB, modelo)
            st.plotly_chart(graficos.oaxaca_detalle(simulador.elasticidades(base)), **estilos.ANCHO)
        estilos.lectura("Las características observables explican el 38,3 % de la brecha de 4,40 puntos en la probabilidad de subutilización y "
                        "el 27,8 % de la brecha de 8,12 puntos en la de subocupación por horas. En el modelo B, la informalidad (1,87 pp) y la "
                        "posición ocupacional (0,62 pp) concentran la parte explicada; la rama de actividad no contribuye (−0,20 pp). La "
                        "especificación lineal reproduce la partición (37,1 % y 28,9 %).")
        tabla = OB.pivot_table(index="componente", columns=["modelo", "especificacion"], values="valor_pp").round(2)
        with st.expander("Tabla completa de la descomposición (pp)"):
            st.dataframe(tabla, **estilos.ANCHO)
            descargar(OB, "oaxaca_blinder_2022_2025.csv")


# ------------------------------------------------------------------------------------------------
# 3. Mapa territorial
# ------------------------------------------------------------------------------------------------
def mapa() -> None:
    st.markdown("#### Subutilización por departamento")
    st.markdown('<div class="aviso"><b>Transparencia sobre los datos.</b> El artículo compara Nariño con el total nacional. '
                "Este mapa es un <b>cálculo complementario</b> con el mismo protocolo auditado sobre los microdatos de la GEIH: "
                "Nariño y el total nacional coinciden con la Tabla 4 del artículo. Los nueve departamentos sin publicación anual del DANE "
                "aparecen en gris por defecto, porque su muestra no representa al departamento.</div>", unsafe_allow_html=True)
    deps = datos.departamental()
    if deps.empty:
        st.error("No hay datos departamentales en data/departamental/.")
        return
    c1, c2, c3 = st.columns([2, 1, 1])
    variable = c1.selectbox("Variable", list(datos.INDICADORES), index=3, format_func=lambda k: datos.INDICADORES[k])
    anios = sorted(deps["anio"].unique())
    anio = c2.selectbox("Año", anios, index=len(anios) - 1)
    incluir = c3.toggle("Incluir departamentos no representativos", value=False)
    d = deps[deps["anio"] == anio].copy()

    ruta = mapas.archivo_geo()
    if ruta is None:
        st.warning("No se encontró la geometría de Colombia en `data/geo/`. Ejecute `python scripts/descargar_geo.py` y confirme el "
                   "archivo en el repositorio, o copie allí el Shapefile/GeoJSON del Marco Geoestadístico Nacional (véase README). "
                   "La tabla sigue disponible.")
        if st.button("Descargar la geometría ahora (fuentes públicas sin clave)"):
            try:
                with st.spinner("Descargando y validando la geometría…"):
                    _, fuente = geodatos.descargar(datos.GEO)
                st.success(f"Geometría guardada desde: {fuente}.")
                st.rerun()
            except Exception as e:
                st.error(str(e))
    else:
        try:
            gj = mapas.asignar_codigos(mapas.cargar_geometria(str(ruta)), d)
            escala = "Blues_r" if variable in ("TGP", "TO") else "Reds"
            fig = mapas.coropleta(gj, d, variable, variable if variable != "pct_SIH" else "% SIH", escala, incluir,
                                  formato=lambda v: fmt(v, 1, " %"))
            st.plotly_chart(fig, **estilos.ANCHO, config={"displaylogo": False, "scrollZoom": False})
            sin_geo = mapas.faltantes(gj, d)
            if sin_geo:
                st.caption("Sin polígono en la geometría cargada: " + ", ".join(sin_geo))
        except Exception as e:                                  # la app nunca muestra un mapa roto
            st.warning(f"No se pudo dibujar el mapa con el archivo `{ruta.name}` ({e}). Se muestra la tabla.")

    rep = d[d["publicacion_anual_dane"]].sort_values(variable, ascending=False).reset_index(drop=True)
    rep.index += 1
    nac = datos.valor(IND, "Colombia", int(anio), variable) if variable in IND.columns else float("nan")
    if "52" in set(rep["cod_dane"]):
        pos = int(rep.index[rep["cod_dane"] == "52"][0])
        vn = float(rep.loc[rep["cod_dane"] == "52", variable].iloc[0])
        texto = (f"En {anio}, Nariño ocupa el puesto {pos} de {len(rep)} en {datos.INDICADORES[variable].split(' · ')[0]} "
                 f"({fmt(vn, 1, ' %')}"
                 + (f"; total nacional {fmt(nac, 1, ' %')}" if nac == nac else "") + "). ")
        if variable == "LU1":
            texto += "Su desocupación es de las más bajas del país; compárelo con LU4 o con la latencia para ver la subutilización que LU1 no registra."
        elif variable in ("LU4", "Latencia", "pct_SIH"):
            texto += "La posición relativa del departamento cambia frente a LU1: este es el argumento central del artículo a escala territorial."
        estilos.lectura(texto)
    vista = rep[["departamento", variable, "LU1", "LU4", "Latencia", "n_subutilizados"]].rename(
        columns={"departamento": "Departamento", "n_subutilizados": "Registros subutilizados (muestra)"})
    st.dataframe(vista.style.format({c: (lambda v: fmt(v, 2)) for c in vista.columns if c not in ("Departamento", "Registros subutilizados (muestra)")}),
                 **estilos.ANCHO, height=420)
    estilos.nota(f"Cálculo complementario de los autores con microdatos GEIH {anio} (Marco 2018, factor FEX_C18 anualizado). "
                 "Sin errores estándar por ausencia de variables de diseño muestral. Para extender el mapa a 2022–2025, véase "
                 "`scripts/indicadores_departamentales_colab.py`.")
    descargar(d, f"indicadores_departamentales_{anio}.csv")


# ------------------------------------------------------------------------------------------------
# 4. Econometría planeativa
# ------------------------------------------------------------------------------------------------
def planeativa() -> None:
    st.markdown("#### Escenarios de política sobre la estructura de resultados")
    st.markdown('<div class="aviso"><b>Ejercicio planeativo, no una nueva regresión.</b> El simulador parte de las contribuciones '
                "por variable de la descomposición de Oaxaca-Blinder del artículo (Tabla 7). Cerrar una fracción <i>s</i> de la diferencia "
                "de composición de una variable cambia la probabilidad de Nariño en −<i>s</i>·E<sub>k</sub> (aproximación lineal). "
                "Las fracciones están acotadas entre 0 y 100 %, de modo que el efecto nunca supera el componente explicado. "
                "La vida media de la trayectoria y el traspaso de la inversión son <b>supuestos del usuario</b>: el artículo no los estima.</div>",
                unsafe_allow_html=True)
    modelo = st.radio("Variable laboral de interés", ["B", "A"], horizontal=True, format_func=lambda m: simulador.MODELOS[m])
    base = simulador.base_desde_tabla(OB, modelo)
    el = simulador.elasticidades(base)

    st.markdown("##### 1 · Elasticidades de cierre (derivadas del artículo)")
    vista = el[["variable", "contribucion_pp", "ee_pp", "efecto_cierre_total_pp", "elasticidad_cierre", "efecto_por_10pct_pp", "significativa_95"]].copy()
    vista.columns = ["Variable", "Contribución E_k (pp)", "Error estándar (pp)", "Efecto del cierre total (pp)",
                     "Elasticidad de cierre", "Efecto por cada 10 % de cierre (pp)", "Distinta de cero (95 %)"]
    st.dataframe(vista.style.format({"Contribución E_k (pp)": lambda v: fmt(v, 2), "Error estándar (pp)": lambda v: fmt(v, 2),
                                     "Efecto del cierre total (pp)": lambda v: fmt_signo(v, 2),
                                     "Elasticidad de cierre": lambda v: fmt_signo(100 * v, 1, " %"),
                                     "Efecto por cada 10 % de cierre (pp)": lambda v: fmt_signo(v, 3),
                                     "Distinta de cero (95 %)": lambda v: "Sí" if v else "No"}),
                 hide_index=True, **estilos.ANCHO)
    estilos.nota(f"Elasticidad de cierre = −E_k / P<sub>Nariño</sub>, con P<sub>Nariño</sub> = {fmt(base.p_narino, 2, ' %')}: cambio proporcional "
                 "de la probabilidad de Nariño si su composición en la variable igualara a la del resto del país.")

    st.markdown("##### 2 · Escenario")
    c1, c2 = st.columns(2)
    cierres = {}
    with c1:
        st.markdown("**Cierre directo de brechas de composición**")
        candidatas = ["INFORMAL", "POSICION", "ESCOLARIDAD", "ZONA"] if modelo == "B" else ["ESCOLARIDAD", "ZONA", "EDAD_GRUPO", "SEXO"]
        for v in candidatas:
            cierres[v] = st.slider(simulador.ETIQUETAS[v], 0, 100, 0, 5, format="%d %%", key=f"s_{modelo}_{v}") / 100
    with c2:
        st.markdown("**Canal ilustrativo de inversión**")
        usar_inv = st.checkbox("Activar canal de inversión → informalidad", value=False, disabled=(modelo != "B"),
                               help="Solo en el modelo B, que incluye la informalidad.")
        inversion = st.slider("Aumento de la inversión (%)", 0, int(simulador.LIMITE_INVERSION), 10, 1, disabled=not usar_inv)
        traspaso = st.slider("Traspaso supuesto: puntos de cierre de la brecha de informalidad por cada 1 % de inversión",
                             0.0, simulador.LIMITE_TRASPASO, 0.5, 0.1, disabled=not usar_inv)
        st.caption("Parámetro ilustrativo elegido por el usuario. El artículo no estima el efecto de la inversión sobre la informalidad.")
        if usar_inv and modelo == "B":
            extra = simulador.cierre_por_inversion(inversion, traspaso)
            cierres["INFORMAL"] = min(1.0, cierres.get("INFORMAL", 0) + extra)
            st.markdown(f"Cierre implícito de la brecha de informalidad: **{fmt(100 * extra, 1, ' %')}** "
                        f"(total aplicado: {fmt(100 * cierres['INFORMAL'], 1, ' %')}, máximo 100 %).")
        st.markdown("**Dinámica supuesta**")
        vida = st.slider("Vida media del ajuste (años)", 0.5, 10.0, 3.0, 0.5)
        tipo = st.radio("Tipo de choque", ["permanente", "transitorio"], horizontal=True)

    r = simulador.efecto_largo_plazo(base, cierres)
    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(estilos.kpi("Probabilidad inicial · Nariño", fmt(r["p_inicial"], 2, " %")), unsafe_allow_html=True)
    k2.markdown(estilos.kpi("Efecto de largo plazo", fmt_signo(r["delta_pp"], 2, " pp"),
                            f"IC 95 %: {fmt(r['inf_pp'], 2)} a {fmt(r['sup_pp'], 2)} pp", rojo=True), unsafe_allow_html=True)
    k3.markdown(estilos.kpi("Probabilidad resultante", fmt(r["p_final"], 2, " %"), f"cambio relativo {fmt_signo(100 * r['cambio_relativo'], 1, ' %')}"),
                unsafe_allow_html=True)
    k4.markdown(estilos.kpi("Brecha con el resto del país", fmt(r["brecha_final"], 2, " pp"), f"inicial {fmt(r['brecha_inicial'], 2, ' pp')}"),
                unsafe_allow_html=True)

    st.markdown("##### 3 · Trayectoria tipo impulso-respuesta (normalizada)")
    tr = simulador.trayectoria(r["delta_pp"], vida, 10, tipo)
    st.plotly_chart(graficos.trayectoria(tr, r["delta_pp"], r["inf_pp"], r["sup_pp"]), **estilos.ANCHO)
    if abs(r["delta_pp"]) < 1e-9:
        estilos.lectura("Sin cierre de brechas el escenario coincide con la situación observada: mueva los controles para construir un escenario.")
    else:
        mitad = tr.loc[tr["porcentaje_del_efecto"].abs() >= 49.999, "periodo"]
        estilos.lectura(f"El escenario cambia la probabilidad de Nariño en {fmt_signo(r['delta_pp'], 2)} puntos a largo plazo, "
                        f"{fmt(abs(r['cierre_brecha_pct']), 1, ' %')} de la brecha observada de {fmt(base.diferencia, 2)} puntos. "
                        + (f"Con la vida media supuesta, la mitad del efecto se alcanza hacia el año {int(mitad.iloc[0])}. " if tipo == "permanente" and len(mitad) else "")
                        + "Aun con el cierre total de todas las brechas de composición, el componente no explicado "
                        f"({fmt(datos.ob(modelo, 'no_explicado'), 2)} pp) permanece: la composición no agota la diferencia.")
    estilos.nota("Banda: ±1,96 errores estándar bootstrap de las contribuciones usadas, sin covarianzas; refleja la incertidumbre de las "
                 "estimaciones del artículo, no la del supuesto dinámico ni del traspaso de inversión.")


# ------------------------------------------------------------------------------------------------
# 5. Asistente investigativo
# ------------------------------------------------------------------------------------------------
@st.cache_resource(show_spinner=False)
def indice() -> asistente.Indice:
    return asistente.Indice(datos.corpus() + asistente.NOTAS_APP)


def chat() -> None:
    st.markdown("#### Pregúntele al artículo")
    try:
        secretos = st.secrets
    except Exception:
        secretos = None
    clave = asistente.clave_api(secretos)
    if clave:
        st.caption("Modo: recuperación de pasajes + redacción con LLM (clave configurada). Cada afirmación cita su pasaje.")
    else:
        st.caption("Modo: recuperación de pasajes y respuesta extractiva (sin clave de API). Configure `ANTHROPIC_API_KEY` en "
                   "`st.secrets` para respuestas redactadas.")
    c1, c2 = st.columns([1, 1])
    idioma = c1.selectbox("Idioma de los pasajes", ["es", "en"], format_func=lambda x: {"es": "Español", "en": "Inglés"}[x])
    k = c2.slider("Pasajes recuperados", 3, 10, 6)
    sugerencias = ["¿Qué es la latencia y cuánto vale en Nariño?", "¿Por qué la brecha cambia de signo entre LU1 y LU4?",
                   "¿Qué explica la descomposición de Oaxaca-Blinder?", "¿Cuáles son las limitaciones del estudio?",
                   "¿Cómo funciona el simulador de econometría planeativa?", "¿Quiénes integran el equipo y qué rol tiene cada uno?"]
    if "historial" not in st.session_state:
        st.session_state.historial = []
    cols = st.columns(3)
    elegida = None
    for i, s in enumerate(sugerencias):
        if cols[i % 3].button(s, key=f"sug{i}", **estilos.ANCHO):
            elegida = s
    if st.button("Nueva conversación"):
        st.session_state.historial = []
    for m in st.session_state.historial:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])
            if m.get("fuentes"):
                with st.expander("Pasajes citados"):
                    st.markdown(m["fuentes"])
    pregunta = st.chat_input("Escriba su pregunta sobre resultados, conceptos, metodología, roles o el simulador") or elegida
    if not pregunta:
        return
    with st.chat_message("user"):
        st.markdown(pregunta)
    idx = indice()
    hits, q = idx.buscar(pregunta, k, idioma)
    if not hits:
        hits, q = idx.buscar(pregunta, k, None)
    if hits and not idx.pertinente(q, hits):
        hits = []
    fuentes = "\n".join(f"**[{j + 1}]** {asistente.etiqueta(p)} — {p['text'][:420]}{'…' if len(p['text']) > 420 else ''}" for j, p in enumerate(hits))
    with st.chat_message("assistant"):
        if not hits:
            texto = "Esa información no está en el artículo ni en las notas de la aplicación. Pruebe con otros términos (por ejemplo, LU4, latencia, Oaxaca-Blinder)."
        else:
            texto = ""
            if clave:
                try:
                    with st.spinner("Redactando con los pasajes recuperados…"):
                        texto = asistente.redactar_con_llm(pregunta, hits, st.session_state.historial, clave, asistente.modelo_api(secretos))
                except Exception as e:
                    st.caption(f"No se pudo usar el LLM ({type(e).__name__}); se entrega la respuesta extractiva.")
            if not texto:
                texto = asistente.respuesta_extractiva(hits, q) or "Los pasajes recuperados se muestran abajo."
                texto = "*Respuesta extractiva (frases textuales de los pasajes citados):* " + texto
        st.markdown(texto)
        if hits:
            with st.expander("Pasajes citados"):
                st.markdown(fuentes)
    st.session_state.historial += [{"role": "user", "content": pregunta},
                                   {"role": "assistant", "content": texto, "fuentes": fuentes}]


# ------------------------------------------------------------------------------------------------
# 6. Metodología y trazabilidad
# ------------------------------------------------------------------------------------------------
def metodologia() -> None:
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### Ficha técnica")
        st.markdown("""
- **Fuente:** microdatos de la GEIH (DANE), 2021–2025, doce meses por año.
- **Unidad de análisis:** persona de 15 años y más (población en edad de trabajar).
- **Ponderación:** factor de expansión mensual dividido entre los meses procesados del año.
- **Comparación:** Nariño frente al total nacional (Enfoques 1 y 2) y frente al resto del país (Enfoque 3).
- **Auditoría:** la base de 2022–2025 se reconstruyó desde los microdatos crudos y superó 145 verificaciones contra el artículo y el DANE (desviación máxima de LU1 frente al DANE: 0,15 puntos).
- **Diseño:** descriptivo y comparativo de cortes transversales repetidos; no establece causalidad.
""")
        st.markdown("#### Limitaciones")
        st.markdown("\n".join(f"- {x}" for x in contenido.LIMITACIONES))
    with c2:
        st.markdown("#### Glosario")
        for k, v in contenido.GLOSARIO.items():
            st.markdown(f"**{k}.** {v}")
    st.markdown("#### Trazabilidad de los datos de la aplicación")
    traz = pd.DataFrame([
        ("data/articulo/indicadores_narino_colombia.csv", "Tabla 4 del artículo; cotas estrictas y composición 2022–2025 de la base auditada; composición 2021 calculada de la Tabla 4"),
        ("data/articulo/zona_sexo_2022_2025.csv", "Tabla 6 del artículo"),
        ("data/articulo/disimilitud.csv", "Figura 3 y sección 7.7 del artículo"),
        ("data/articulo/oaxaca_blinder_2022_2025.csv", "Tabla 7 del artículo (logit y lineal, con errores estándar bootstrap)"),
        ("data/articulo/corpus_articulo.json", "Texto del artículo en español e inglés, dividido en pasajes para el asistente"),
        ("data/departamental/indicadores_departamentales_*.csv", "Cálculo complementario por departamento con el protocolo auditado (no reportado en el artículo)"),
        ("data/geo/", "Geometría departamental local (Marco Geoestadístico Nacional del DANE u otra fuente con código DANE)"),
    ], columns=["Archivo", "Origen"])
    st.dataframe(traz, hide_index=True, **estilos.ANCHO)
    st.markdown("#### Cómo citar")
    st.markdown(contenido.CITA)


{"Inicio y equipo": inicio, "Resultados clave": resultados, "Mapa territorial": mapa,
 "Econometría planeativa": planeativa, "Asistente investigativo": chat, "Metodología y trazabilidad": metodologia}[seccion]()

st.markdown(f'<div class="pie">{contenido.TITULO} · {contenido.SEMINARIO} · Universidad de Nariño. '
            "Datos: GEIH-DANE; cálculos de los autores. La aplicación presenta resultados del artículo y no reestima modelos.</div>",
            unsafe_allow_html=True)

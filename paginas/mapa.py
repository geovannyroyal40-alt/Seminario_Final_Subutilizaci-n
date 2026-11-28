"""Mapa territorial: Nariño frente a los 32 departamentos y Bogotá, en mapa de calor, mini-mapas, matriz y ranking."""
import streamlit as st

from src import datos, estilos, geodatos, graficos, mapas, territorio
from src.datos import fmt
from src.estilos import ANCHO

CONF = {"displayModeBar": False, "scrollZoom": False}
INDICADORES_MATRIZ = {"LU1": "LU1", "LU2": "LU2", "LU3": "LU3", "LU4": "LU4", "Latencia": "Latencia", "pct_SIH": "% SIH", "TGP": "TGP", "TO": "TO"}


def _geometria(d):
    """Geometría de Colombia o None, con aviso y botón de descarga si falta."""
    ruta = mapas.archivo_geo()
    if ruta is None:
        estilos.aviso("<b>Falta la geometría de Colombia en <code>data/geo/</code>.</b> Ejecute <code>python scripts/descargar_geo.py</code> "
                      "y confirme el archivo en el repositorio, o copie allí el Shapefile/GeoJSON del Marco Geoestadístico Nacional del DANE. "
                      "Mientras tanto se muestran el ranking y la matriz de calor.")
        if st.button("Descargar la geometría ahora (fuentes públicas sin clave)"):
            try:
                with st.spinner("Descargando y validando la geometría…"):
                    _, fuente = geodatos.descargar(datos.GEO)
                st.success(f"Geometría guardada desde: {fuente}.")
                st.rerun()
            except Exception as e:
                st.error(str(e))
        return None
    try:
        return mapas.cargar_geometria(str(ruta), tuple(zip(d["cod_dane"], d["departamento"])))
    except Exception as e:                                   # nunca un mapa roto: se informa y se mantienen las demás vistas
        estilos.aviso(f"<b>No se pudo leer la geometría</b> <code>{ruta.name}</code>: {e}. Se muestran el ranking y la matriz de calor.")
        return None


def render() -> None:
    estilos.titulo_pagina("Herramientas · Territorio", "Nariño frente a todo el país",
                          "Mapa de calor de los 32 departamentos y Bogotá con el mismo protocolo de medición del artículo. Permite ver, al "
                          "mismo tiempo, el nivel de cada indicador en todo el territorio y la distancia de cada departamento frente a Nariño.")
    estilos.aviso("<b>Sobre los datos.</b> Los valores departamentales son un <b>cálculo complementario</b> de los autores con los microdatos "
                  "de la GEIH y el protocolo auditado (no se reportan en el artículo); Nariño y el total nacional coinciden con la Tabla 4. "
                  "Nueve departamentos no tienen publicación anual del DANE (Arauca, Casanare, Putumayo, San Andrés, Amazonas, Guainía, Guaviare, "
                  "Vaupés y Vichada): aparecen con color atenuado y marcados con †, y no entran en los puestos ni en la escala de color.")
    deps = datos.departamental()
    if deps.empty:
        st.error("No hay datos departamentales en data/departamental/.")
        return
    ind = datos.indicadores()

    c1, c2, c3, c4 = st.columns([1.6, 1.9, 0.8, 1.3], gap="medium")
    variable = c1.selectbox("Indicador", list(datos.INDICADORES), index=3, format_func=lambda k: datos.INDICADORES[k])
    modos = list(territorio.MODOS)
    if hasattr(st, "segmented_control"):
        modo = c2.segmented_control("Comparación", modos, default="nivel", format_func=lambda m: territorio.MODOS[m]) or "nivel"
    else:
        modo = c2.radio("Comparación", modos, format_func=lambda m: territorio.MODOS[m], horizontal=True)
    anios = sorted(deps["anio"].unique())
    anio = c3.selectbox("Año", anios, index=len(anios) - 1)
    atenuar = c4.toggle("Atenuar muestras no representativas", value=True)
    d = deps[deps["anio"] == anio].reset_index(drop=True)
    nac = datos.valor(ind, "Colombia", int(anio), variable) if variable in ind.columns else float("nan")
    prep = territorio.preparar(d, variable, modo, nac, atenuar)
    corto = territorio.CORTO[variable]
    rep = d[d["publicacion_anual_dane"]]
    mayores = int((rep[variable] > prep["narino"]).sum())
    p_lu1, n_rep = territorio.puesto(d, "LU1")

    estilos.fila_kpis([
        estilos.kpi(f"Nariño · {corto} · {anio}", fmt(prep["narino"], 1, " %"), f"total nacional: {fmt(nac, 1, ' %')}", acento=True),
        estilos.kpi(f"Puesto de Nariño en {corto}", f"{prep['puesto']} de {prep['n_rep']}", "1 = valor más alto entre departamentos representativos"),
        estilos.kpi("Puesto de Nariño en LU1", f"{p_lu1} de {n_rep}", "la tasa de desocupación, como referencia"),
        estilos.kpi(f"Departamentos con {corto} mayor", f"{mayores} de {prep['n_rep'] - 1}", "sin contar a Nariño"),
    ])

    geo = _geometria(d)
    subt = {"nivel": "Color: nivel del indicador.", "narino": "Color: diferencia de cada departamento frente a Nariño (rojo, mayor; azul, menor).",
            "nacional": "Color: diferencia frente al total nacional (rojo, por encima; azul, por debajo)."}[modo]
    estilos.figura("M.1", f"{datos.INDICADORES[variable]} en Colombia, {anio}", subt + " Contorno oscuro: Nariño.")
    c1, c2 = st.columns([3, 2], gap="medium")
    with c1:
        if geo is not None:
            fig = mapas.coropleta(geo, prep["valores"], prep["textos"], prep["escala"], prep["zmin"], prep["zmax"], prep["barra"],
                                  prep["atenuados"], etiqueta_narino=prep["etiqueta"], centrar_cero=prep["centrar"])
            st.plotly_chart(fig, config=CONF, **ANCHO)
            sin = mapas.faltantes(geo, d)
            if sin:
                estilos.nota("Sin polígono en la geometría cargada: " + ", ".join(sin) + ".")
    with c2:
        vista = d if not atenuar else rep
        st.plotly_chart(graficos.ranking(vista, variable, nac, f"{corto} (%)"), config=CONF, **ANCHO)

    if modo == "narino":
        texto = (f"{mayores} de los {prep['n_rep'] - 1} departamentos representativos registran un {corto} mayor que Nariño "
                 f"({fmt(prep['narino'], 1, ' %')}). Los tonos rojos señalan dónde el indicador supera al de Nariño y los azules, dónde es menor.")
    elif variable == "LU1":
        texto = (f"Con la tasa de desocupación, Nariño ocupa el puesto {prep['puesto']} de {prep['n_rep']}: está entre los departamentos de menor "
                 "desempleo. Cambie a LU4 o a la latencia para ver cómo se desplaza en el mapa.")
    else:
        texto = (f"Con {corto}, Nariño ocupa el puesto {prep['puesto']} de {prep['n_rep']}, frente al puesto {p_lu1} con la tasa de desocupación. "
                 "El cambio de posición entre indicadores es el argumento central del artículo, observado ahora en todo el territorio.")
    estilos.lectura(texto)

    # Mini-mapas: de LU1 a LU4 -------------------------------------------------------------------------
    estilos.figura("M.2", f"Del desempleo a la subutilización: la posición de Nariño en LU1, LU2, LU3 y LU4, {anio}",
                   "Color: posición relativa de cada departamento en cada indicador (claro, menor; oscuro, mayor).")
    if geo is not None:
        pct = territorio.percentiles(d, ["LU1", "LU2", "LU3", "LU4"])
        cols = st.columns(4, gap="small")
        for col, k in zip(cols, ["LU1", "LU2", "LU3", "LU4"]):
            p, n = territorio.puesto(d, k)
            vals = dict(zip(d["cod_dane"], pct[k]))
            textos = {c: f"<b>{nm}</b><br>{k}: {fmt(v, 1, ' %')}" for c, nm, v in zip(d["cod_dane"], d["departamento"], d[k])}
            col.markdown(f'<div class="fig"><div class="tit" style="text-align:center">{k} · Nariño {p}.º de {n}</div></div>',
                         unsafe_allow_html=True)
            col.plotly_chart(mapas.coropleta(geo, vals, textos, mapas.ESCALA_CALIDA, 0, 1, "", prep["atenuados"], alto=340,
                                             mostrar_barra=False), config=CONF, **ANCHO)
        estilos.lectura(f"Nariño pasa del puesto {territorio.puesto(d, 'LU1')[0]} en LU1 al {territorio.puesto(d, 'LU4')[0]} en LU4: "
                        "a medida que la medida incorpora el subempleo por horas, el departamento se oscurece en el mapa.")
    else:
        estilos.nota("Los mini-mapas se muestran cuando la geometría de Colombia está disponible.")

    # Matriz de calor ---------------------------------------------------------------------------------
    estilos.figura("M.3", f"Matriz de calor: todos los departamentos en todos los indicadores, {anio}",
                   "Filas ordenadas por LU4; color: posición relativa en cada columna; texto: valor del indicador (%).")
    orden = d.sort_values(["publicacion_anual_dane", "LU4"], ascending=[False, False]).reset_index(drop=True)
    pct = territorio.percentiles(orden, list(INDICADORES_MATRIZ))
    st.plotly_chart(graficos.matriz_calor(orden, INDICADORES_MATRIZ, pct, set(orden.loc[~orden["publicacion_anual_dane"], "cod_dane"])),
                    config=CONF, **ANCHO)
    estilos.nota("<b>Nota.</b> † Departamento sin publicación anual del DANE (muestra no representativa); su posición relativa se calcula frente "
                 f"a los {n_rep} departamentos representativos. Cálculo complementario de los autores con microdatos GEIH {anio} "
                 "(Marco 2018, factor FEX_C18 anualizado), sin errores estándar por ausencia de variables de diseño muestral. Para extender "
                 "el mapa a 2022–2025, véase <code>scripts/indicadores_departamentales_colab.py</code>.")

    with st.expander("Tabla completa por departamento"):
        tabla = orden[["departamento", "LU1", "LU2", "LU3", "LU4", "Latencia", "pct_SIH", "n_subutilizados"]].rename(
            columns={"departamento": "Departamento", "pct_SIH": "% SIH", "n_subutilizados": "Registros subutilizados"})
        tabla["Departamento"] = [n + (" †" if not r else "") for n, r in zip(orden["departamento"], orden["publicacion_anual_dane"])]
        estilos.tabla(tabla, None, formatos={c: (lambda x: fmt(x, 1)) for c in ["LU1", "LU2", "LU3", "LU4", "Latencia", "% SIH"]}
                      | {"Registros subutilizados": lambda x: fmt(x, 0)}, destacar=lambda r: r["Departamento"] == "Nariño")
        st.download_button("Descargar datos (CSV)", d.to_csv(index=False).encode("utf-8"), f"indicadores_departamentales_{anio}.csv", "text/csv")

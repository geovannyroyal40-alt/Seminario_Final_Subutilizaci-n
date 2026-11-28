"""Mapa territorial: coropleta departamental con geometría local y ranking."""
import streamlit as st

from src import datos, estilos, geodatos, graficos, mapas
from src.datos import fmt
from src.estilos import ANCHO

ETIQUETA_CORTA = {"LU1": "LU1", "LU2": "LU2", "LU3": "LU3", "LU4": "LU4", "Latencia": "Latencia", "TGP": "TGP", "TO": "TO", "pct_SIH": "% SIH"}


def render() -> None:
    estilos.titulo_pagina("Herramientas · Territorio", "Nariño en el mapa de la subutilización",
                          "El artículo compara Nariño con el total nacional. Este mapa sitúa al departamento frente a los demás con el mismo "
                          "protocolo de medición, para mostrar que el cambio de ordenamiento entre LU1 y LU4 también ocurre a escala territorial.")
    estilos.aviso("<b>Transparencia sobre los datos.</b> Los valores por departamento son un <b>cálculo complementario</b> de los autores con los "
                  "microdatos de la GEIH y el protocolo auditado; no se reportan en el artículo. Nariño y el total nacional coinciden con la "
                  "Tabla 4. Los nueve departamentos sin publicación anual del DANE aparecen en gris por defecto: su muestra no representa al "
                  "departamento.")
    deps = datos.departamental()
    if deps.empty:
        st.error("No hay datos departamentales en data/departamental/.")
        return
    ind = datos.indicadores()

    c1, c2, c3 = st.columns([2.2, 1, 1.4], gap="medium")
    variable = c1.selectbox("Variable", list(datos.INDICADORES), index=3, format_func=lambda k: datos.INDICADORES[k])
    anios = sorted(deps["anio"].unique())
    anio = c2.selectbox("Año", anios, index=len(anios) - 1)
    incluir = c3.toggle("Incluir departamentos no representativos", value=False)
    d = deps[deps["anio"] == anio].copy()
    rep = d[d["publicacion_anual_dane"]].sort_values(variable, ascending=False).reset_index(drop=True)
    rep.index += 1
    nac = datos.valor(ind, "Colombia", int(anio), variable) if variable in ind.columns else float("nan")
    corto = ETIQUETA_CORTA[variable]

    if "52" in set(rep["cod_dane"]):
        pos = int(rep.index[rep["cod_dane"] == "52"][0])
        vn = float(rep.loc[rep["cod_dane"] == "52", variable].iloc[0])
        r1 = d[d["publicacion_anual_dane"]].sort_values("LU1", ascending=False).reset_index(drop=True)
        pos_lu1 = int(r1.index[r1["cod_dane"] == "52"][0]) + 1
        estilos.fila_kpis([
            estilos.kpi(f"Nariño · {corto} · {anio}", fmt(vn, 1, " %"), f"total nacional: {fmt(nac, 1, ' %')}", acento=True),
            estilos.kpi(f"Puesto de Nariño en {corto}", f"{pos} de {len(rep)}", "1 = valor más alto entre departamentos representativos"),
            estilos.kpi("Puesto de Nariño en LU1", f"{pos_lu1} de {len(rep)}", "comparación con la tasa de desocupación"),
        ])

    estilos.figura("M.1", f"{datos.INDICADORES[variable]}, por departamento, {anio}", "Contorno oscuro: Nariño.")
    ruta = mapas.archivo_geo()
    c1, c2 = st.columns([3, 2], gap="medium")
    with c1:
        if ruta is None:
            estilos.aviso("<b>Falta la geometría de Colombia en <code>data/geo/</code>.</b> Ejecute <code>python scripts/descargar_geo.py</code> "
                          "y confirme el archivo en el repositorio, o copie allí el Shapefile/GeoJSON del Marco Geoestadístico Nacional del DANE "
                          "(véase el README). El ranking de la derecha sigue disponible.")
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
                escala = mapas.ESCALA_FRIA if variable in ("TGP", "TO") else mapas.ESCALA_CALIDA
                fig = mapas.coropleta(gj, d, variable, corto, escala, incluir, formato=lambda v: fmt(v, 1, " %"))
                st.plotly_chart(fig, config={"displaylogo": False, "scrollZoom": False, "displayModeBar": False}, **ANCHO)
                sin_geo = mapas.faltantes(gj, d)
                if sin_geo:
                    estilos.nota("Sin polígono en la geometría cargada: " + ", ".join(sin_geo))
            except Exception as e:                       # nunca un mapa roto: se informa y se mantiene el ranking
                estilos.aviso(f"<b>No se pudo dibujar el mapa</b> con el archivo <code>{ruta.name}</code> ({e}). El ranking sigue disponible.")
    with c2:
        st.plotly_chart(graficos.ranking(rep if not incluir else d, variable, nac, f"{corto} (%)"), config={"displayModeBar": False}, **ANCHO)

    if variable == "LU1":
        texto = "La desocupación de Nariño es de las más bajas del país. Compare con LU4 o con la latencia para ver la subutilización que LU1 no registra."
    elif variable in ("LU4", "Latencia", "pct_SIH", "LU2"):
        texto = ("La posición relativa de Nariño cambia frente a LU1: el departamento que figura entre los de menor desocupación se ubica más arriba "
                 "cuando la medida incluye el subempleo por horas. Es el argumento central del artículo, ahora a escala territorial.")
    else:
        texto = "TGP y TO describen la participación y la ocupación: en Nariño ambas son altas, lo que es coherente con un ajuste por horas y no por desempleo."
    estilos.lectura(texto)
    estilos.nota(f"<b>Nota.</b> Cálculo complementario de los autores con microdatos GEIH {anio} (Marco 2018, factor FEX_C18 anualizado). Sin errores "
                 "estándar por ausencia de variables de diseño muestral. Para extender el mapa a 2022–2025, véase "
                 "<code>scripts/indicadores_departamentales_colab.py</code>.")
    with st.expander("Tabla completa por departamento"):
        vista = rep[["departamento", variable, "LU1", "LU4", "Latencia", "n_subutilizados"]].rename(
            columns={"departamento": "Departamento", "n_subutilizados": "Registros subutilizados (muestra)"})
        vista = vista.loc[:, ~vista.columns.duplicated()]
        estilos.tabla(vista.reset_index(names="Puesto"), None,
                      formatos={c: (lambda x: fmt(x, 2)) for c in vista.columns if c not in ("Departamento", "Registros subutilizados (muestra)")}
                      | {"Registros subutilizados (muestra)": lambda x: fmt(x, 0)},
                      destacar=lambda r: r["Departamento"] == "Nariño")
        st.download_button("Descargar datos (CSV)", d.to_csv(index=False).encode("utf-8"), f"indicadores_departamentales_{anio}.csv", "text/csv")

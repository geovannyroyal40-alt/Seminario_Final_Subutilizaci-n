"""Mapa coroplético de los 33 departamentos de Colombia, con geometría local y sin servicios externos.

Decisiones de diseño
--------------------
* Los polígonos se dibujan como áreas rellenas en ejes cartesianos (longitud, latitud) con escala 1:1.
  Cerca del ecuador la distorsión es mínima y se evitan dos fallas frecuentes de los mapas geográficos de
  Plotly: polígonos «invertidos» por el sentido de giro del GeoJSON y encuadres que se ajustan a un solo
  departamento. No hay teselas, Mapbox ni claves de API.
* San Andrés, Providencia y Santa Catalina se reubica en un recuadro (ampliado tres veces), como en la
  cartografía oficial, para no reducir el territorio continental.
* La geometría se lee de `data/geo/` (GeoJSON o Shapefile). Con `geopandas` se reproyecta a WGS84 y se
  simplifica; sin `geopandas` se lee el GeoJSON con la biblioteca estándar y se reduce el número de vértices.
* El departamento se identifica por código DANE, por código ISO 3166-2 (CO-NAR) o por nombre normalizado.
"""
from __future__ import annotations

import json
import unicodedata
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.datos import GEO
from src.estilos import GRIS, LINEA, NOCHE, PAPEL, TINTA

ESCALA_CALIDA = [[0, "#f7ebdd"], [0.35, "#e3a983"], [0.7, "#c0603d"], [1, "#7e2714"]]
ESCALA_FRIA = [[0, "#e6edf5"], [0.5, "#7d9fc4"], [1, "#12233d"]]
ESCALA_DIVERGENTE = [[0, "#2f5f8f"], [0.25, "#8fb0d1"], [0.5, "#f7f3ea"], [0.75, "#e3a983"], [1, "#8f2f1c"]]

CAMPOS_CODIGO = ["DPTO_CCDGO", "dpto_ccdgo", "DPTO", "dpto", "COD_DEPTO", "cod_dane", "DPTO_CODE", "CODIGO_DEP", "COD_DPTO"]
CAMPOS_ISO = ["shapeISO", "iso_3166_2", "ISO_3166_2", "iso_code", "ISO"]
CAMPOS_NOMBRE = ["DPTO_CNMBR", "dpto_cnmbr", "NOMBRE_DPT", "nombre_dpt", "DPTO_NOMBRE", "departamento", "shapeName", "NAME_1", "name"]
ISO_A_DANE = {"AMA": "91", "ANT": "05", "ARA": "81", "ATL": "08", "BOL": "13", "BOY": "15", "CAL": "17", "CAQ": "18", "CAS": "85",
              "CAU": "19", "CES": "20", "CHO": "27", "COR": "23", "CUN": "25", "DC": "11", "GUA": "94", "GUV": "95", "HUI": "41",
              "LAG": "44", "MAG": "47", "MET": "50", "NAR": "52", "NSA": "54", "PUT": "86", "QUI": "63", "RIS": "66", "SAN": "68",
              "SAP": "88", "SUC": "70", "TOL": "73", "VAC": "76", "VAU": "97", "VID": "99"}
ALIAS = {"BOGOTA": "11", "BOGOTA D C": "11", "SANTAFE DE BOGOTA D C": "11", "DISTRITO CAPITAL": "11", "BOGOTA DISTRITO CAPITAL": "11",
         "SAN ANDRES": "88", "ARCHIPIELAGO DE SAN ANDRES PROVIDENCIA Y SANTA CATALINA": "88",
         "SAN ANDRES PROVIDENCIA Y SANTA CATALINA": "88", "SAN ANDRES Y PROVIDENCIA": "88", "GUAJIRA": "44", "LA GUAJIRA": "44",
         "NORTE SANTANDER": "54", "VALLE": "76", "VALLE DEL CAUCA": "76", "QUINDIO": "63", "QUINDIO DEPARTMENT": "63"}
SAN_ANDRES, NARINO = "88", "52"
RECUADRO = {"escala": 3.0, "caja": (-79.35, -76.85, 11.1, 13.4)}   # ubicación del recuadro insular
MAX_VERTICES = 600


def _norm(s) -> str:
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper()
    s = " ".join(s.replace(".", " ").replace(",", " ").replace("-", " ").split())
    for pref in ("DEPARTAMENTO DE ", "DEPARTAMENTO DEL ", "DEPARTAMENTO "):
        if s.startswith(pref):
            s = s[len(pref):]
    return s


def codigo_de(props: dict, nombres_dane: dict) -> str | None:
    """Código DANE de dos dígitos a partir de las propiedades de un polígono."""
    for c in CAMPOS_CODIGO:
        v = props.get(c)
        if v not in (None, "") and str(v).split(".")[0].isdigit():
            return f"{int(str(v).split('.')[0]):02d}"
    for c in CAMPOS_ISO:
        v = str(props.get(c) or "")
        if v.upper().startswith("CO-") and v[3:].upper() in ISO_A_DANE:
            return ISO_A_DANE[v[3:].upper()]
    for c in CAMPOS_NOMBRE:
        if props.get(c):
            n = _norm(props[c])
            if n in ALIAS or n in nombres_dane:
                return ALIAS.get(n) or nombres_dane.get(n)
            if "SAN ANDRES" in n:
                return SAN_ANDRES
            if "BOGOTA" in n:
                return "11"
    return None


def _anillos(geom: dict) -> list[list[tuple]]:
    """Anillos exteriores de un Polygon o MultiPolygon como listas de (lon, lat).

    Los huecos se omiten: los enclaves (Bogotá dentro de Cundinamarca) se dibujan encima porque los departamentos
    se pintan de mayor a menor área.
    """
    if not geom:
        return []
    if geom["type"] == "Polygon":
        return [[(float(x), float(y)) for x, y, *_ in geom["coordinates"][0]]] if geom["coordinates"] else []
    if geom["type"] == "MultiPolygon":
        return [[(float(x), float(y)) for x, y, *_ in p[0]] for p in geom["coordinates"] if p]
    if geom["type"] == "GeometryCollection":
        return [r for g in geom.get("geometries", []) for r in _anillos(g)]
    return []


def _area(anillos: list[list[tuple]]) -> float:
    """Área aproximada (grados²) por la fórmula del polígono, sumando los anillos exteriores."""
    return sum(abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(r, r[1:] + r[:1]))) / 2 for r in anillos)


def _reducir(anillo: list[tuple], maximo: int = MAX_VERTICES) -> list[tuple]:
    if len(anillo) <= maximo:
        return anillo
    paso = len(anillo) / maximo
    return [anillo[int(i * paso)] for i in range(maximo)] + [anillo[-1]]


def _a_recuadro(anillos: list[list[tuple]]) -> list[list[tuple]]:
    xs = [x for r in anillos for x, _ in r]
    ys = [y for r in anillos for _, y in r]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    x0, x1, y0, y1 = RECUADRO["caja"]
    ancho, alto = (max(xs) - min(xs)) or 1e-6, (max(ys) - min(ys)) or 1e-6
    k = min(RECUADRO["escala"], 0.8 * (x1 - x0) / ancho, 0.8 * (y1 - y0) / alto)    # ampliación que cabe en el recuadro
    dx, dy = (x0 + x1) / 2, (y0 + y1) / 2
    return [[(dx + k * (x - cx), dy + k * (y - cy)) for x, y in r] for r in anillos]


def archivo_geo() -> Path | None:
    for patron in ("*.geojson", "*.json", "*.shp"):
        archivos = sorted(GEO.glob(patron))
        if archivos:
            return archivos[0]
    return None


def _leer_geojson(ruta: Path) -> dict:
    try:
        import geopandas as gpd
        gdf = gpd.read_file(ruta)
        if gdf.crs is not None and gdf.crs.to_epsg() != 4326:
            gdf = gdf.to_crs(4326)
        gdf["geometry"] = gdf.geometry.simplify(0.004, preserve_topology=True)
        return json.loads(gdf.to_json(drop_id=True))
    except ImportError:
        if ruta.suffix.lower() == ".shp":
            raise RuntimeError("Para leer un Shapefile se requiere geopandas (incluido en requirements.txt).")
        return json.loads(ruta.read_text(encoding="utf-8"))


@st.cache_data(show_spinner="Preparando la geometría de Colombia…")
def cargar_geometria(ruta: str, nombres: tuple) -> dict:
    """Devuelve {código DANE: {"nombre", "anillos", "centro"}} para todos los departamentos reconocidos.

    `nombres`: pares (código, nombre) de la tabla departamental, para emparejar por nombre si hace falta.
    """
    gj = _leer_geojson(Path(ruta))
    if gj.get("type") == "Topology":
        raise RuntimeError("El archivo es TopoJSON; conviértalo a GeoJSON (scripts/descargar_geo.py lo hace automáticamente).")
    nombres_dane = {_norm(n): c for c, n in nombres}
    deps: dict = {}
    for f in gj.get("features", []):
        props = f.get("properties") or {}
        iso_pais = str(props.get("adm0_a3") or props.get("ADM0_A3") or props.get("shapeGroup") or "COL").upper()
        if iso_pais not in ("COL", "CO"):
            continue                                        # p. ej., Natural Earth trae todos los países
        cod = codigo_de(props, nombres_dane)
        anillos = [_reducir(r) for r in _anillos(f.get("geometry")) if len(r) >= 4]
        if not cod or not anillos:
            continue
        deps.setdefault(cod, {"anillos": []})["anillos"].extend(anillos)
    if len(deps) < 20:
        raise RuntimeError(f"La geometría solo permitió identificar {len(deps)} departamentos; se esperaban 33.")
    for cod, d in deps.items():
        if cod == SAN_ANDRES:
            d["anillos"] = _a_recuadro(d["anillos"])
        mayor = max(d["anillos"], key=len)
        d["centro"] = (sum(x for x, _ in mayor) / len(mayor), sum(y for _, y in mayor) / len(mayor))
        d["area"] = _area(d["anillos"])
    return dict(sorted(deps.items(), key=lambda kv: -kv[1]["area"]))     # de mayor a menor: los enclaves quedan encima


# Colores ------------------------------------------------------------------------------------------
def _hex(c: str) -> tuple:
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def color_en(escala: list, t: float) -> str:
    """Interpola linealmente una escala [[pos, '#rrggbb'], ...] en t ∈ [0, 1]."""
    t = min(1.0, max(0.0, float(t)))
    for (p0, c0), (p1, c1) in zip(escala, escala[1:]):
        if t <= p1:
            u = 0.0 if p1 == p0 else (t - p0) / (p1 - p0)
            a, b = _hex(c0), _hex(c1)
            return "#" + "".join(f"{round(a[i] + u * (b[i] - a[i])):02x}" for i in range(3))
    return escala[-1][1]


def _rgba(hex_: str, alfa: float) -> str:
    r, g, b = _hex(hex_)
    return f"rgba({r},{g},{b},{alfa})"


# Figura ---------------------------------------------------------------------------------------------
def coropleta(geo: dict, valores: dict, textos: dict, escala: list, zmin: float, zmax: float, titulo_barra: str,
              atenuados: set | None = None, alto: int = 640, mostrar_barra: bool = True, etiqueta_narino: str | None = None,
              formato_barra=None, centrar_cero: bool = False) -> go.Figure:
    """Coropleta de todos los departamentos con `valores` (código → número).

    `textos`: código → texto de la ventana emergente. `atenuados`: códigos dibujados con transparencia
    (muestras no representativas). Con `centrar_cero` la escala es simétrica alrededor de 0 (modo diferencia).
    """
    atenuados = atenuados or set()
    if centrar_cero:
        m = max(abs(zmin), abs(zmax)) or 1
        zmin, zmax = -m, m
    rango = (zmax - zmin) or 1
    fig = go.Figure()
    for cod, d in geo.items():
        v = valores.get(cod)
        if v is None or v != v:
            relleno = "#e6dfd0"
        else:
            relleno = color_en(escala, (v - zmin) / rango)
            if cod in atenuados:
                relleno = _rgba(relleno, 0.5)
        xs, ys = [], []
        for r in d["anillos"]:
            xs += [p[0] for p in r] + [None]
            ys += [p[1] for p in r] + [None]
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", fill="toself", fillcolor=relleno,
                                 line=dict(color=PAPEL, width=0.8), hoveron="fills", hoverinfo="text",
                                 text=textos.get(cod, ""), name="", showlegend=False))
    if NARINO in geo:                                         # contorno y rótulo del departamento de estudio
        xs, ys = [], []
        for r in geo[NARINO]["anillos"]:
            xs += [p[0] for p in r] + [None]
            ys += [p[1] for p in r] + [None]
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color=NOCHE, width=2.6), hoverinfo="skip", showlegend=False))
        if etiqueta_narino:
            cx, cy = geo[NARINO]["centro"]
            fig.add_annotation(x=cx, y=cy, ax=25, ay=78, text=f"<b>{etiqueta_narino}</b>", showarrow=True, arrowhead=0,
                               arrowwidth=1.4, arrowcolor=NOCHE, font=dict(size=12.5, color=NOCHE),
                               bgcolor="rgba(255,253,248,.92)", bordercolor=NOCHE, borderwidth=1, borderpad=4)
    if SAN_ANDRES in geo:                                     # marco del recuadro insular
        x0, x1, y0, y1 = RECUADRO["caja"]
        fig.add_shape(type="rect", x0=x0, x1=x1, y0=y0, y1=y1, line=dict(color="#b9ae98", width=1, dash="dot"))
        fig.add_annotation(x=x0, y=y1, text="San Andrés y Providencia (recuadro)", showarrow=False, xanchor="left", yanchor="bottom",
                           font=dict(size=10, color=GRIS))
    if mostrar_barra:                                         # traza invisible que dibuja la barra de color
        fig.add_trace(go.Scatter(x=[None], y=[None], mode="markers", hoverinfo="skip", showlegend=False,
                                 marker=dict(colorscale=escala, cmin=zmin, cmax=zmax, color=[zmin], showscale=True,
                                             colorbar=dict(title=dict(text=titulo_barra, side="right", font=dict(size=12)),
                                                           thickness=12, len=0.7, outlinewidth=0, x=1.0, tickfont=dict(size=11),
                                                           tickformat=formato_barra or ".1f"))))
    fig.update_xaxes(visible=False, range=[-79.6, -66.6], fixedrange=True)
    fig.update_yaxes(visible=False, range=[-4.4, 13.6], scaleanchor="x", scaleratio=1, fixedrange=True)
    fig.update_layout(height=alto, margin=dict(l=0, r=0, t=4, b=0), plot_bgcolor=PAPEL, paper_bgcolor=PAPEL, separators=",.",
                      font=dict(family="Inter, system-ui, sans-serif", size=12, color=TINTA), dragmode=False,
                      hoverlabel=dict(bgcolor="white", bordercolor=LINEA, font=dict(color=TINTA, size=12.5)))
    return fig


def faltantes(geo: dict, df: pd.DataFrame) -> list[str]:
    return sorted(df.loc[~df["cod_dane"].isin(set(geo)), "departamento"].tolist())

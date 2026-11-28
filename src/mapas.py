"""Mapa coroplético departamental con geometría local (sin API keys, sin teselas externas).

La geometría se busca en `data/geo/`: un GeoJSON (`*.geojson` / `*.json`) o un Shapefile (`*.shp`).
Con `geopandas` disponible se lee cualquiera de los dos, se reproyecta a WGS84 y se simplifica; sin
`geopandas` se lee el GeoJSON con la biblioteca estándar. El mapa se dibuja con `plotly.graph_objects.
Choropleth` sobre geometría vectorial propia (`fitbounds="locations"`, fondo base oculto), por lo que no
requiere token de Mapbox ni conexión a servicios de teselas.
"""
from __future__ import annotations

import json
import unicodedata
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.datos import GEO
from src.estilos import NOCHE, PAPEL, TINTA

ESCALA_CALIDA = [[0, "#f7ebdd"], [0.35, "#e3a983"], [0.7, "#c0603d"], [1, "#7e2714"]]
ESCALA_FRIA = [[0, "#e6edf5"], [0.5, "#7d9fc4"], [1, "#12233d"]]

CAMPOS_CODIGO = ["DPTO_CCDGO", "dpto_ccdgo", "DPTO", "dpto", "COD_DEPTO", "cod_dane", "DPTO_CODE", "CODIGO_DEP"]
CAMPOS_NOMBRE = ["DPTO_CNMBR", "dpto_cnmbr", "NOMBRE_DPT", "nombre_dpt", "DPTO_NOMBRE", "departamento", "NAME_1", "name"]


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper()
    for a, b in (("BOGOTA, D.C.", "BOGOTA"), ("SANTAFE DE BOGOTA D.C", "BOGOTA"), ("BOGOTA D.C.", "BOGOTA"),
                 ("ARCHIPIELAGO DE SAN ANDRES, PROVIDENCIA Y SANTA CATALINA", "SAN ANDRES"),
                 ("SAN ANDRES, PROVIDENCIA Y SANTA CATALINA", "SAN ANDRES"), ("ARCHIPIELAGO DE SAN ANDRES", "SAN ANDRES"),
                 ("NORTE SANTANDER", "NORTE DE SANTANDER"), ("VALLE", "VALLE DEL CAUCA")):
        if s == a:
            s = b
    return " ".join(s.replace(".", " ").replace(",", " ").split())


def archivo_geo() -> Path | None:
    for patron in ("*.geojson", "*.json", "*.shp"):
        archivos = sorted(GEO.glob(patron))
        if archivos:
            return archivos[0]
    return None


@st.cache_data(show_spinner="Cargando geometría departamental…")
def cargar_geometria(ruta: str) -> dict:
    """Devuelve un FeatureCollection WGS84 con la propiedad `cod_dane` (dos dígitos) en cada departamento."""
    ruta_p = Path(ruta)
    try:
        import geopandas as gpd
        gdf = gpd.read_file(ruta_p)
        if gdf.crs is not None and gdf.crs.to_epsg() != 4326:
            gdf = gdf.to_crs(4326)
        gdf["geometry"] = gdf.geometry.simplify(0.01, preserve_topology=True)   # ~1 km: suficiente para escala nacional
        gj = json.loads(gdf.to_json())
    except ImportError:
        if ruta_p.suffix.lower() == ".shp":
            raise RuntimeError("Para leer un Shapefile se requiere geopandas (incluido en requirements.txt).")
        with open(ruta_p, encoding="utf-8") as fh:
            gj = json.load(fh)
    feats = gj.get("features", [])
    if not feats:
        raise RuntimeError("El archivo geográfico no contiene polígonos.")
    props = feats[0].get("properties", {})
    campo_cod = next((c for c in CAMPOS_CODIGO if c in props), None)
    campo_nom = next((c for c in CAMPOS_NOMBRE if c in props), None)
    for f in feats:
        p = f.setdefault("properties", {})
        cod = p.get(campo_cod) if campo_cod else None
        p["cod_dane"] = f"{int(float(cod)):02d}" if cod not in (None, "") and str(cod).replace(".", "").isdigit() else None
        p["nombre_norm"] = _norm(p.get(campo_nom, "")) if campo_nom else ""
    return gj


def asignar_codigos(gj: dict, deps: pd.DataFrame) -> dict:
    """Si la geometría no trae código DANE, lo asigna por nombre normalizado."""
    por_nombre = {_norm(n): c for c, n in zip(deps["cod_dane"], deps["departamento"])}
    for f in gj["features"]:
        p = f["properties"]
        if not p.get("cod_dane"):
            p["cod_dane"] = por_nombre.get(p.get("nombre_norm", ""))
    return gj


def coropleta(gj: dict, df: pd.DataFrame, col: str, titulo: str, escala=None,
              incluir_no_representativos: bool = False, formato=None) -> go.Figure:
    """Coropleta con los departamentos representativos coloreados y el resto en gris."""
    fmt = formato or (lambda v: f"{v:.1f}")
    escala = escala or ESCALA_CALIDA
    rep = df if incluir_no_representativos else df[df["publicacion_anual_dane"]]
    gris = df[~df["cod_dane"].isin(rep["cod_dane"])]
    codigos_geo = {f["properties"]["cod_dane"] for f in gj["features"] if f["properties"].get("cod_dane")}
    fig = go.Figure()
    if len(gris):
        fig.add_trace(go.Choropleth(
            geojson=gj, featureidkey="properties.cod_dane", locations=gris["cod_dane"], z=[0] * len(gris),
            colorscale=[[0, "#ddd5c4"], [1, "#ddd5c4"]], showscale=False, marker_line_color=PAPEL, marker_line_width=0.6,
            customdata=gris[["departamento"]].values,
            hovertemplate="<b>%{customdata[0]}</b><br>Sin publicación anual del DANE: muestra no representativa<extra></extra>"))
    texto = [fmt(v) for v in rep[col]]
    fig.add_trace(go.Choropleth(
        geojson=gj, featureidkey="properties.cod_dane", locations=rep["cod_dane"], z=rep[col], colorscale=escala,
        marker_line_color=PAPEL, marker_line_width=0.6, text=texto, customdata=rep[["departamento", "n_subutilizados"]].values,
        colorbar=dict(title=dict(text=titulo, side="right"), thickness=12, len=0.75, outlinewidth=0),
        hovertemplate="<b>%{customdata[0]}</b><br>" + titulo + ": %{text}<br>Registros subutilizados en la muestra: %{customdata[1]:,}<extra></extra>"))
    narino = rep[rep["cod_dane"] == "52"]
    if len(narino) and "52" in codigos_geo:      # contorno de Nariño, departamento de estudio
        fig.add_trace(go.Choropleth(geojson=gj, featureidkey="properties.cod_dane", locations=["52"], z=[0],
                                    colorscale=[[0, "rgba(0,0,0,0)"], [1, "rgba(0,0,0,0)"]], showscale=False,
                                    marker_line_color=NOCHE, marker_line_width=2.6, hoverinfo="skip"))
    fig.update_geos(fitbounds="locations", visible=False, projection_type="mercator", bgcolor=PAPEL)
    fig.update_layout(height=640, margin=dict(l=0, r=0, t=6, b=0), paper_bgcolor=PAPEL, separators=",.",
                      font=dict(family="Inter, system-ui, sans-serif", size=13, color=TINTA),
                      hoverlabel=dict(bgcolor="white", font=dict(color=TINTA)))
    return fig


def faltantes(gj: dict, df: pd.DataFrame) -> list[str]:
    codigos = {f["properties"].get("cod_dane") for f in gj["features"]}
    return sorted(df.loc[~df["cod_dane"].isin(codigos), "departamento"].tolist())

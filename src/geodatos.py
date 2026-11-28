"""Obtención de la geometría departamental de Colombia para `data/geo/`.

Se prueban, en orden, fuentes públicas que no requieren clave. Cada descarga se filtra a Colombia y se valida
(al menos 30 departamentos identificables) antes de guardarse como `data/geo/colombia_departamentos.geojson`.
También puede convertirse un Shapefile local del Marco Geoestadístico Nacional (MGN) del DANE.
"""
from __future__ import annotations

import json
import urllib.request
from pathlib import Path

NOMBRE = "colombia_departamentos.geojson"
AGENTE = {"User-Agent": "subutilizacion-narino/1.1 (aplicacion academica)"}


def _json(url: str, tiempo: int) -> dict:
    with urllib.request.urlopen(urllib.request.Request(url, headers=AGENTE), timeout=tiempo) as r:
        return json.loads(r.read().decode("utf-8"))


def _geoboundaries(tiempo: int) -> dict:
    meta = _json("https://www.geoboundaries.org/api/current/gbOpen/COL/ADM1/", tiempo)
    url = meta.get("simplifiedGeometryGeoJSON") or meta.get("gjDownloadURL")
    return _json(url, tiempo)


FUENTES = [
    ("geoBoundaries (gbOpen, Colombia ADM1, geometría simplificada)", _geoboundaries),
    ("GeoJSON de departamentos con códigos DANE (gist de John Guerra)",
     lambda t: _json("https://gist.githubusercontent.com/john-guerra/43c7656821069d00dcbc/raw/Colombia.geo.json", t)),
    ("Servicio ArcGIS con la capa de departamentos (DPTO_CCDGO)",
     lambda t: _json("https://vgv.unidadvictimas.gov.co/server/rest/services/Caracterizacion/Consulta/MapServer/0/query"
                     "?where=1%3D1&outFields=DPTO_CCDGO,DPTO_CNMBR&returnGeometry=true&outSR=4326&maxAllowableOffset=0.005&f=geojson", t)),
    ("Natural Earth 1:10m, divisiones de primer nivel (filtrado a Colombia)",
     lambda t: _json("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_1_states_provinces.geojson", t)),
]


def _solo_colombia(gj: dict) -> dict:
    feats = []
    for f in gj.get("features", []):
        p = f.get("properties") or {}
        pais = str(p.get("adm0_a3") or p.get("ADM0_A3") or p.get("shapeGroup") or "COL").upper()
        if pais in ("COL", "CO") and f.get("geometry"):
            feats.append(f)
    return {"type": "FeatureCollection", "features": feats}


def _valida(gj: dict) -> bool:
    return len(gj.get("features", [])) >= 30


def descargar(destino: Path, tiempo: int = 90) -> tuple[Path, str]:
    """Descarga la primera fuente válida a `destino/colombia_departamentos.geojson`. Devuelve (ruta, fuente)."""
    destino.mkdir(parents=True, exist_ok=True)
    errores = []
    for nombre, obtener in FUENTES:
        try:
            gj = _solo_colombia(obtener(tiempo))
            if not _valida(gj):
                errores.append(f"{nombre}: {len(gj['features'])} polígonos (se esperaban al menos 30)")
                continue
            ruta = destino / NOMBRE
            ruta.write_text(json.dumps(gj, ensure_ascii=False), encoding="utf-8")
            return ruta, nombre
        except Exception as e:                       # red, formato o servicio caído: se prueba la siguiente fuente
            errores.append(f"{nombre}: {type(e).__name__}: {e}")
    raise RuntimeError("No se pudo descargar la geometría. " + " | ".join(errores))


def desde_shapefile(shp: Path, destino: Path, tolerancia: float = 0.004) -> Path:
    """Convierte un Shapefile (p. ej., MGN_DPTO_POLITICO.shp del DANE) a GeoJSON WGS84 simplificado."""
    import geopandas as gpd
    gdf = gpd.read_file(shp)
    if gdf.crs is not None and gdf.crs.to_epsg() != 4326:
        gdf = gdf.to_crs(4326)
    gdf["geometry"] = gdf.geometry.simplify(tolerancia, preserve_topology=True)
    destino.mkdir(parents=True, exist_ok=True)
    ruta = destino / NOMBRE
    gdf.to_file(ruta, driver="GeoJSON")
    return ruta

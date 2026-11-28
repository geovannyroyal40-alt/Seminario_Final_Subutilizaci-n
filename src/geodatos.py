"""Obtención de la geometría departamental de Colombia para `data/geo/`.

Se intenta, en orden, con fuentes públicas que no requieren clave. Cada archivo descargado se valida
(FeatureCollection con al menos 30 polígonos departamentales) antes de guardarse. También puede
convertirse un Shapefile local del Marco Geoestadístico Nacional (MGN) del DANE.
"""
from __future__ import annotations

import json
import urllib.request
from pathlib import Path

FUENTES = [
    ("Servicio ArcGIS con capa de departamentos (códigos DANE DPTO_CCDGO)",
     "https://vgv.unidadvictimas.gov.co/server/rest/services/Caracterizacion/Consulta/MapServer/0/query"
     "?where=1%3D1&outFields=DPTO_CCDGO,DPTO_CNMBR&returnGeometry=true&outSR=4326&maxAllowableOffset=0.005&f=geojson"),
    ("GeoJSON de departamentos de Colombia (gist de John Guerra, derivado de cartografía oficial)",
     "https://gist.githubusercontent.com/john-guerra/43c7656821069d00dcbc/raw/Colombia.geo.json"),
]
NOMBRE = "colombia_departamentos.geojson"


def _valida(gj: dict) -> bool:
    feats = gj.get("features") if isinstance(gj, dict) else None
    return bool(feats) and len(feats) >= 30 and all(f.get("geometry") for f in feats)


def descargar(destino: Path, tiempo: int = 60) -> tuple[Path, str]:
    """Descarga la primera fuente válida a `destino/colombia_departamentos.geojson`. Devuelve (ruta, fuente)."""
    destino.mkdir(parents=True, exist_ok=True)
    errores = []
    for nombre, url in FUENTES:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "subutilizacion-narino/1.0"})
            with urllib.request.urlopen(req, timeout=tiempo) as r:
                gj = json.loads(r.read().decode("utf-8"))
            if not _valida(gj):
                errores.append(f"{nombre}: respuesta sin polígonos suficientes")
                continue
            ruta = destino / NOMBRE
            with open(ruta, "w", encoding="utf-8") as fh:
                json.dump(gj, fh, ensure_ascii=False)
            return ruta, nombre
        except Exception as e:                       # red, formato o servicio caído: se prueba la siguiente fuente
            errores.append(f"{nombre}: {type(e).__name__}: {e}")
    raise RuntimeError("No se pudo descargar la geometría. " + " | ".join(errores))


def desde_shapefile(shp: Path, destino: Path, tolerancia: float = 0.005) -> Path:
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

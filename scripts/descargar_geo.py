"""Descarga o prepara la geometría departamental de Colombia en data/geo/.

Uso (desde la raíz del repositorio):
    python scripts/descargar_geo.py                      # descarga desde fuentes públicas sin clave
    python scripts/descargar_geo.py --shp RUTA/MGN.shp   # convierte un Shapefile del MGN del DANE

Después, confirme el archivo en Git para que la app lo lea localmente:
    git add data/geo/colombia_departamentos.geojson && git commit -m "Geometría departamental"
"""
import argparse
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from src.geodatos import desde_shapefile, descargar  # noqa: E402

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--shp", type=Path, help="Shapefile local de departamentos (MGN del DANE)")
    a = ap.parse_args()
    destino = RAIZ / "data" / "geo"
    if a.shp:
        ruta = desde_shapefile(a.shp, destino)
        print(f"Geometría convertida: {ruta}")
    else:
        ruta, fuente = descargar(destino)
        print(f"Geometría descargada de: {fuente}\nArchivo: {ruta}")

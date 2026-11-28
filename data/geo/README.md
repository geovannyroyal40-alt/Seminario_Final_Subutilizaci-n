# Geometría departamental de Colombia

La app lee el primer `*.geojson`, `*.json` o `*.shp` de esta carpeta. No usa mapas en línea ni claves de API.

**Opción 1 (recomendada para entregar):** ejecute desde la raíz del repositorio

    python scripts/descargar_geo.py

y confirme el archivo generado (`colombia_departamentos.geojson`) en Git.

**Opción 2 (fuente oficial):** descargue del Geoportal del DANE el Marco Geoestadístico Nacional (MGN), nivel
departamento, descomprímalo y conviértalo con

    python scripts/descargar_geo.py --shp RUTA/MGN_DPTO_POLITICO.shp

El archivo debe traer el código DANE del departamento (`DPTO_CCDGO`, `DPTO` o similar); si solo trae el nombre,
la app lo empareja por nombre normalizado.

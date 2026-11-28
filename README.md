# Subutilización de la fuerza de trabajo en Nariño y Colombia (2021–2025)

Aplicación web en **Streamlit** que presenta, visualiza y explica los resultados del artículo
*Subutilización de la fuerza de trabajo en Nariño y Colombia: medición, latencia, estructura laboral y brechas
frente a la desocupación (2021–2025)* — Seminario de Investigación Regional 2, Programa de Economía, Universidad de Nariño.

| Integrante | Rol |
|---|---|
| Geovanny Andrés Betancourt Andrade | Análisis de datos y modelamiento econométrico |
| Cristian Santiago Benítez Villota | Revisión de literatura, marco conceptual y contextualización socioeconómica |
| Andrés Geovanny Acosta López | Sistematización de indicadores laborales, redacción de resultados y síntesis de políticas |

Asesor: Julio César Riascos Hermoza. Los roles se editan en `src/contenido.py`.

## Qué contiene la app

Navegación en cuatro bloques, en el orden argumentativo del artículo:

| Bloque | Página | Contenido |
|---|---|---|
| Presentación | Portada | Hallazgos centrales, resumen ejecutivo accesible y guía de recorrido |
| | Equipo, hipótesis y rúbrica | Autoría y roles, hipótesis H1–H3, tres enfoques y alineación con cada criterio de la rúbrica |
| Resultados | I · Medición y latencia | Enfoque 1: validación con el DANE, LU1–LU4, brecha y latencia, sensibilidad, composición, zona y sexo |
| | II · Estructura y explicación | Enfoques 2 y 3: disimilitud, Oaxaca-Blinder, robustez y confrontación de los tres enfoques |
| Herramientas | Mapa territorial | Mapa de calor de los 33 departamentos (nivel, diferencia frente a Nariño o frente al total nacional), mini-mapas LU1–LU4, matriz de calor y ranking |
| | Econometría planeativa | Elasticidades de cierre derivadas de la Tabla 7, escenarios acotados y trayectoria impulso-respuesta |
| | Asistente investigativo | Chat bilingüe con recuperación BM25 sobre el artículo y fichas de datos, preguntas de seguimiento, LLM opcional en flujo con `st.secrets` y respaldo extractivo |
| Referencia | Metodología y trazabilidad | Ficha técnica, glosario, limitaciones, origen de cada dato y resultado de la auditoría |

**Principios.** La app no reestima modelos ni usa datos sintéticos. Las cifras de los textos de lectura se calculan desde
los datos (`src/hallazgos.py`) y la auditoría las compara con el artículo. Los únicos parámetros que no salen del
artículo —vida media del ajuste y traspaso de la inversión en el simulador— están rotulados como supuestos del usuario.

**Diseño.** Fondo arena, tarjetas marfil con sombra suave, barra lateral azul noche y acentos terracota (Nariño) frente a
azul (Colombia); títulos en Fraunces y texto en Inter. Tablas en estilo APA, figuras y tablas numeradas por página
(I.1, II.1…) con su correspondencia en el artículo. Los contrastes de color cumplen WCAG AA (verificado en la auditoría).

## Asistente investigativo

El asistente responde preguntas sobre el artículo en español o en inglés y cita cada fuente con [n]. Combina cinco piezas:

1. **Corpus.** Los pasajes del artículo en los dos idiomas, las notas de la app y **fichas de datos** generadas desde los
   CSV de `data/`: una por territorio y año (Tabla 4), por zona y sexo (Tabla 6), por población en la disimilitud, por
   modelo de Oaxaca-Blinder (Tabla 7), por fila de la validación con el DANE y por departamento, más un ranking
   departamental. Las preguntas por una cifra concreta se responden con el valor exacto.
2. **Idioma automático.** Detecta si la pregunta está en español o en inglés y busca primero en ese idioma.
3. **Seguimiento.** «¿Y en Colombia?» o «¿y en 2024?» se completan con la consulta anterior; si el seguimiento nombra
   algo ajeno al artículo («¿y en Francia?»), se rechaza.
4. **Recuperación.** BM25 con raíces Snowball por idioma, sinónimos bilingües y reordenamiento por año, territorio, grupo
   e indicador; las preguntas ajenas al artículo se rechazan por cobertura.
5. **Respuesta.** Con `ANTHROPIC_API_KEY`, un LLM redacta en flujo citando solo los pasajes; sin clave, la respuesta es
   extractiva.

Evaluación (`python scripts/evaluar_asistente.py --guardar`), en modo extractivo:

| Conjunto | Versión anterior | Versión actual |
|---|---|---|
| Ajuste (40 preguntas, ocho tipos) | 21 de 40 | 39 de 40 |
| Control, redactado aparte (17 preguntas) | 10 de 17 | 17 de 17 |

La auditoría exige al menos 90 % en el conjunto de ajuste y 85 % en el de control.

## Auditoría

```bash
python scripts/auditoria.py
```

Comprueba 361 puntos en diez grupos —datos, concordancia con el artículo, identidades contables, mapa departamental,
simulador, asistente, mapa (cuatro formatos de geometría, modos de comparación, enclaves), contraste de color, ejecución de
las ocho páginas y calidad del código— y escribe `AUDITORIA.md` y
`data/auditoria/auditoria.json`, que la página de Metodología muestra. La única verificación pendiente en la entrega es
la geometría de Colombia, que se agrega con `scripts/descargar_geo.py`.

## Estructura

```
├── app.py                          # configuración, sistema visual y navegación
├── requirements.txt
├── AUDITORIA.md                    # resultado de la última auditoría
├── assets/                         # logotipo e ícono de la barra lateral (SVG)
├── .streamlit/
│   ├── config.toml                 # tema: paleta, barra lateral y bordes
│   └── secrets.toml.example        # clave opcional del asistente
├── paginas/                        # una página por archivo
│   ├── portada.py · equipo.py
│   ├── resultados_medicion.py · resultados_estructura.py
│   ├── mapa.py · simulador_pagina.py · asistente_pagina.py
│   └── metodologia.py
├── src/
│   ├── datos.py                    # carga de datos y formato con coma decimal
│   ├── hallazgos.py                # cifras de los textos, calculadas desde los datos
│   ├── contexto.py                 # hallazgos en caché y formato de rangos
│   ├── contenido.py                # textos, equipo, hipótesis, rúbrica, glosario
│   ├── estilos.py                  # CSS y componentes (portada, tarjetas, tablas APA, notas)
│   ├── graficos.py                 # gráficos Plotly
│   ├── mapas.py · geodatos.py      # geometría local y coropleta sin token
│   ├── simulador.py                # econometría planeativa (sin estimación en vivo)
│   └── asistente.py                # BM25 con fichas de datos, idioma, seguimiento, respuesta extractiva y LLM opcional
├── data/
│   ├── articulo/                   # Tablas 4–7, validación DANE, disimilitud y corpus del artículo
│   ├── departamental/              # indicadores por departamento (cálculo complementario)
│   ├── auditoria/                  # resultado de la auditoría (JSON)
│   └── geo/                        # geometría de Colombia (se agrega con el script)
└── scripts/
    ├── auditoria.py                # auditoría automática
    ├── evaluar_asistente.py        # exactitud del asistente en preguntas de control
    ├── descargar_geo.py            # obtiene o convierte la geometría departamental
    ├── colab_geih_completo.py      # pipeline auditado GEIH 2022–2025 (Colab)
    └── indicadores_departamentales_colab.py   # extiende el mapa a 2022–2025
```

## Ejecución local

```bash
git clone https://github.com/<usuario>/<repositorio>.git
cd <repositorio>
python -m venv .venv && source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/descargar_geo.py                         # geometría de Colombia en data/geo/
python scripts/auditoria.py                            # opcional: verifica la app en su entorno
streamlit run app.py
```

Use Python 3.11 o 3.12 y Streamlit 1.46 o posterior (tema de la barra lateral).

## Geometría de Colombia (mapa sin API keys)

El mapa dibuja los polígonos de los 33 departamentos como áreas rellenas en ejes de longitud y latitud con escala 1:1: no usa
Mapbox, teselas ni proyecciones externas, y no depende del sentido de giro del GeoJSON. San Andrés se muestra en un recuadro
ampliado y los enclaves (Bogotá) se dibujan sobre su departamento circundante.

1. **Automático:** `python scripts/descargar_geo.py` prueba, en orden, geoBoundaries (Colombia ADM1), el GeoJSON con códigos DANE
   de John Guerra, un servicio ArcGIS con la capa DANE y Natural Earth 1:10m; filtra a Colombia, valida que haya al menos 30
   departamentos y guarda `data/geo/colombia_departamentos.geojson`.
2. **Oficial (DANE):** descargue del Geoportal del DANE el Marco Geoestadístico Nacional (MGN), nivel departamento, y
   conviértalo con `python scripts/descargar_geo.py --shp RUTA/MGN_DPTO_POLITICO.shp`.
3. **Confirme el archivo en Git** (`git add data/geo/colombia_departamentos.geojson`) para que la app desplegada lo lea localmente.

La app reconoce el departamento por código DANE (`DPTO_CCDGO`, `DPTO`), por código ISO 3166-2 (`CO-NAR`) o por nombre. Si la
geometría falta, la página muestra el ranking y la matriz de calor y ofrece un botón para descargarla; nunca un mapa en blanco.

## Datos departamentales

El artículo compara Nariño con el total nacional. El mapa usa un **cálculo complementario** con el mismo protocolo
auditado sobre la GEIH 2022: Nariño y el total nacional coinciden con la Tabla 4 del artículo. Los nueve departamentos
sin publicación anual del DANE (Arauca, Casanare, Putumayo, San Andrés, Amazonas, Guainía, Guaviare, Vaupés, Vichada)
aparecen en gris por defecto porque su muestra no representa al departamento.

Para extender el mapa a 2022–2025: en Colab, ejecute `scripts/colab_geih_completo.py` sobre la carpeta
`Base_seminario` y luego `scripts/indicadores_departamentales_colab.py`. Copie el CSV resultante a
`data/departamental/`; la app habilita el selector de año automáticamente.

## Despliegue en Streamlit Community Cloud

1. Suba el repositorio a GitHub, con `data/geo/colombia_departamentos.geojson` incluido.
2. En <https://share.streamlit.io> elija **Create app › Deploy a public app from GitHub**, seleccione el repositorio, la
   rama y `app.py`.
3. En **Advanced settings**, elija Python 3.12.
4. Opcional: en **Secrets**, pegue `ANTHROPIC_API_KEY = "..."` para respuestas redactadas por el asistente. Sin clave,
   el asistente responde en modo extractivo.
5. Pulse **Deploy**.

## Cita

Benítez Villota, C. S., Acosta López, A. G., y Betancourt Andrade, G. A. (2026). *Subutilización de la fuerza de trabajo
en Nariño y Colombia: medición, latencia, estructura laboral y brechas frente a la desocupación (2021–2025)* [Artículo de
seminario]. Programa de Economía, Universidad de Nariño.

Datos: Gran Encuesta Integrada de Hogares (GEIH), DANE. Cálculos de los autores.

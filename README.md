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
| | Asistente investigativo (modelo RAG) | Chat bilingüe RAG: recuperación sobre el artículo, sus datos y el conocimiento de la app; generación con LLM vía `st.secrets` y respaldo extractivo |
| Referencia | Metodología y trazabilidad | Ficha técnica, glosario, limitaciones, origen de cada dato y resultado de la auditoría |

**Principios.** La app no reestima modelos ni usa datos sintéticos. Las cifras de los textos de lectura se calculan desde
los datos (`src/hallazgos.py`) y la auditoría las compara con el artículo. Los únicos parámetros que no salen del
artículo —vida media del ajuste y traspaso de la inversión en el simulador— están rotulados como supuestos del usuario.

**Diseño.** Fondo arena, tarjetas marfil con sombra suave, barra lateral azul noche y acentos terracota (Nariño) frente a
azul (Colombia); títulos en Fraunces y texto en Inter. Tablas en estilo APA, figuras y tablas numeradas por página
(I.1, II.1…) con su correspondencia en el artículo. Los contrastes de color cumplen WCAG AA (verificado en la auditoría).

## Asistente investigativo (modelo RAG)

El asistente es un modelo de **recuperación aumentada por generación (RAG)** para resolver dudas sobre la investigación en
español o en inglés: conceptos, resultados, cifras por año, grupo o departamento, comparaciones, tendencias, metodología,
hipótesis, limitaciones, autores y funcionamiento de la app. La página muestra su arquitectura, el corpus y la evaluación.

1. **Corpus.** El artículo en los dos idiomas y sus referencias; **fichas de datos** generadas desde los CSV (Tabla 4 con
   composición, cotas estrictas, población y razón L/(1 − L); brechas de la Tabla 5; evolución de cada indicador; Tablas 6 y
   7; disimilitud; validación con el DANE; departamentos y rankings); el **conocimiento de la app** (`src/contenido.py`:
   glosario, hipótesis, enfoques, supuestos, limitaciones, equipo con ORCID, cita y ficha técnica) y las notas de
   funcionamiento.
2. **Interpretación.** Idioma automático, preguntas de seguimiento («¿y en Colombia?», «¿y en 2024?»), entidades (año,
   territorio, grupo, indicador) e intención (cifra, comparación, tendencia, brecha, sección del artículo).
3. **Recuperación.** BM25 con raíces Snowball por idioma y sinónimos bilingües; una búsqueda por territorio cuando la pregunta
   compara dos; reordenamiento por entidades y sección; filtro de pertinencia.
4. **Generación.** Con `ANTHROPIC_API_KEY` en *Secrets*, un modelo de lenguaje redacta en flujo solo con los pasajes y los
   cita con [n]; si la duda es del tema pero el artículo no la cubre, puede complementar con conocimiento general marcado
   «Fuera del artículo». Sin clave, la respuesta es extractiva (cifras y frases textuales).

Evaluación en modo extractivo (`python scripts/evaluar_asistente.py --guardar`):

| Conjunto | Versión original | Versión actual |
|---|---|---|
| Ajuste (40 preguntas, ocho tipos) | 21 de 40 | 40 de 40 |
| Control, redactado aparte (17) | 10 de 17 | 17 de 17 |
| Dudas abiertas: hipótesis, autores, comparaciones, tendencias (22) | 8 de 22 | 22 de 22 |
| Preguntas nuevas, evaluadas a ciegas (15) | 8 de 15 | 15 de 15 (11 de 15 en la primera corrida, antes de corregir los errores que reveló) |

La auditoría exige al menos 90 %, 85 %, 85 % y 80 % en esos conjuntos.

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

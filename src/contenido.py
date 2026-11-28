"""Textos de la aplicación: créditos, resumen accesible, alineación con la rúbrica y notas metodológicas.

Las cifras citadas aquí son las del artículo final (Tablas 4 a 7); si el artículo cambia, actualícelas
junto con los CSV de `data/articulo/`.
"""

TITULO = "Subutilización de la fuerza de trabajo en Nariño y Colombia"
SUBTITULO = "Medición, latencia, estructura laboral y brechas frente a la desocupación (2021–2025)"
INSTITUCION = "Programa de Economía · Facultad de Ciencias Económicas y Administrativas · Universidad de Nariño"
SEMINARIO = "Seminario de Investigación Regional 2"
ASESOR = "Julio César Riascos Hermoza"

EQUIPO = [
    {"nombre": "Geovanny Andrés Betancourt Andrade", "orcid": "0009-0004-3308-392X",
     "rol": "Análisis de datos y modelamiento econométrico",
     "detalle": "Procesamiento de los microdatos de la GEIH, construcción de indicadores LU1–LU4, auditoría de la base y descomposición de Oaxaca-Blinder."},
    {"nombre": "Cristian Santiago Benítez Villota", "orcid": "0009-0006-9423-6103",
     "rol": "Revisión de literatura, marco conceptual y contextualización socioeconómica",
     "detalle": "Estado del arte, confrontación de enfoques metodológicos y lectura del contexto productivo de Nariño."},
    {"nombre": "Andrés Geovanny Acosta López", "orcid": "0009-0003-1543-6149",
     "rol": "Sistematización de indicadores laborales, redacción de resultados y síntesis de políticas",
     "detalle": "Organización de tablas y figuras, redacción de resultados, discusión y recomendaciones para la medición oficial."},
]

KPI_NOTA = "Cifras de 2025 salvo indicación. Fuente: artículo, Tablas 4 y 7; GEIH-DANE, cálculos de los autores."

RUBRICA = [
    ("Calidad de redacción y estilo académico", "10 %", "Textos de la app en tercera persona, sin juicios de valor; glosario de conceptos.", "Toda la app"),
    ("Estructura y coherencia del artículo", "10 %", "Navegación que sigue la estructura del artículo: problema → método → resultados → discusión.", "Portada · Resultados I y II"),
    ("Justificación, problema y marco teórico", "10 %", "Resumen accesible y definición de la gradación LU1–LU4 (OIT, 2013).", "Portada · Equipo y rúbrica · Metodología"),
    ("Estado del arte y confrontación de enfoques", "15 %", "Los tres enfoques confrontados se presentan por separado con sus resultados.", "Resultados I y II"),
    ("Desarrollo metodológico y resultados", "20 %", "Cifras trazables a las Tablas 4–7; auditoría de 145 verificaciones; datos descargables.", "Resultados I y II · Metodología"),
    ("Discusión y conclusiones", "20 %", "Lectura interpretativa de cada gráfico y síntesis de hallazgos.", "Resultados II · Asistente"),
    ("Normas editoriales, formato y extensión", "5 %", "Tablas y figuras numeradas con notas de fuente; citas en APA 7.", "Toda la app · Metodología"),
    ("Productos tecnológicos asociados", "10 %", "Código reproducible, observatorio con mapa, simulador planeativo y asistente RAG.", "Mapa · Simulador · Asistente"),
]

ENFOQUES = {
    "Enfoque 1 · Indicadores LU1–LU4 y latencia": "Cuánta subutilización existe y cuánta queda fuera de la tasa de desocupación (OIT, 2013).",
    "Enfoque 2 · Índice de disimilitud": "En qué dimensiones difiere la población subutilizada de Nariño de la nacional (Duncan y Duncan, 1955).",
    "Enfoque 3 · Oaxaca-Blinder": "Qué parte de la brecha se debe a diferencias de composición y qué parte no (Fairlie, 2005; Yun, 2004, 2005).",
}

GLOSARIO = {
    "LU1 (tasa de desocupación)": "Desocupados / fuerza de trabajo. En algunos textos aparece como «LUA 1».",
    "LU2": "(Desocupados + subocupados por horas) / fuerza de trabajo.",
    "LU3": "(Desocupados + fuerza de trabajo potencial) / (fuerza de trabajo + fuerza de trabajo potencial).",
    "LU4 (medida compuesta)": "(Desocupados + subocupados por horas + fuerza de trabajo potencial) / fuerza de trabajo ampliada.",
    "Latencia": "Proporción de la población subutilizada que la tasa de desocupación no registra: (SIH + FTP) / (D + SIH + FTP).",
    "Subocupado por horas (SIH)": "Ocupado que desea trabajar más horas, está disponible y trabaja menos de 48 horas semanales.",
    "Fuerza de trabajo potencial (FTP)": "Persona fuera de la fuerza de trabajo que buscó y no está disponible (cota estricta) o que desea trabajar sin haber buscado (cota amplia).",
    "Índice de disimilitud D": "Mitad de la suma de diferencias absolutas entre dos distribuciones: 0 = idénticas, 1 = completamente distintas.",
    "Componente explicado (Oaxaca-Blinder)": "Parte de la brecha atribuible a diferencias en características observables entre Nariño y el resto del país.",
}

FICHA_TECNICA = [
    ("Fuente", "Microdatos de la Gran Encuesta Integrada de Hogares (GEIH) del DANE, 2021–2025, doce meses por año."),
    ("Unidad de análisis", "Persona de 15 años y más (población en edad de trabajar)."),
    ("Ponderación", "Factor de expansión mensual dividido entre los meses procesados del año (FEX_C18 en 2022–2025)."),
    ("Comparación", "Nariño frente al total nacional (Enfoques 1 y 2) y frente al resto del país (Enfoque 3)."),
    ("Auditoría de la base", "La base de 2022–2025 se reconstruyó desde los microdatos crudos y superó 145 verificaciones contra el artículo y el DANE."),
    ("Diseño", "Descriptivo y comparativo de cortes transversales repetidos; no establece causalidad."),
]

LIMITACIONES = [
    "Diseño descriptivo de cortes transversales repetidos: no identifica relaciones causales.",
    "Sin variables de diseño muestral públicas, los indicadores no tienen errores estándar; los de la descomposición provienen de un bootstrap de hogares que no replica el diseño.",
    "La fuerza de trabajo potencial solo puede acotarse por intervalo (cota estricta y amplia); el signo de la brecha de LU4 no depende de la cota, su magnitud sí.",
    "2021 corresponde al marco muestral anterior y no es estrictamente comparable con 2022–2025.",
    "La informalidad se aproxima por la no cotización a pensión.",
]

CITA = ("Benítez Villota, C. S., Acosta López, A. G., y Betancourt Andrade, G. A. (2026). *Subutilización de la fuerza de trabajo "
        "en Nariño y Colombia: medición, latencia, estructura laboral y brechas frente a la desocupación (2021–2025)* "
        "[Artículo de seminario]. Programa de Economía, Universidad de Nariño.")


HIPOTESIS = [
    ("H1", "La latencia de la subutilización en Nariño es mayor que la nacional, de modo que la brecha departamental cambia de signo entre LU1 y LU4.",
     "Consistente: Enfoque 1 (Resultados I)."),
    ("H2", "La disimilitud entre ambas poblaciones es mayor en las variables de estructura laboral que en las sociodemográficas.",
     "Consistente: Enfoque 2 (Resultados II)."),
    ("H3", "La diferencia en la probabilidad de subutilización entre Nariño y el resto del país no se explica en su mayor parte por la composición.",
     "Consistente: Enfoque 3 (Resultados II)."),
]

# Tabla 2 del artículo: confrontación de los tres enfoques metodológicos
CONFRONTACION = [
    ("Pregunta que responde", "Magnitud de la subutilización y fracción no registrada por la desocupación",
     "Dimensiones en que difieren las distribuciones de ambas poblaciones",
     "Parte de la diferencia en la probabilidad de subutilización asociada con características y con coeficientes"),
    ("Referencias", "OIT (2013)", "Duncan y Duncan (1955)", "Oaxaca (1973); Blinder (1973); Fairlie (2005); Yun (2004)"),
    ("Supuestos", "Identificación correcta de búsqueda, disponibilidad y deseo de más horas",
     "Ninguno de forma funcional; comparación univariada", "Especificación correcta; elección de la estructura de referencia"),
    ("Limitaciones", "Cuenta personas, no horas; restricción del cuestionario sobre la disponibilidad",
     "Sesgo al alza con celdas pequeñas; no controla covariación", "Componente no explicado sin lectura causal; dependencia de la referencia"),
]

RECORRIDO = [
    "<b>Portada</b>: los hallazgos en cuatro tarjetas y en lenguaje no técnico.",
    "<b>Equipo y rúbrica</b>: quién hizo qué, hipótesis y cómo responde el proyecto a cada criterio de evaluación.",
    "<b>Resultados I</b>: medición — LU1 a LU4, validación con el DANE, latencia, brecha, sensibilidad, composición, zona y sexo.",
    "<b>Resultados II</b>: estructura y explicación — disimilitud, Oaxaca-Blinder y confrontación de los tres enfoques.",
    "<b>Mapa territorial</b>: Nariño frente a los demás departamentos, con datos y advertencias de representatividad.",
    "<b>Econometría planeativa</b>: escenarios acotados construidos sobre la descomposición del artículo.",
    "<b>Asistente investigativo (modelo RAG)</b>: dudas sobre la investigación, respondidas con los pasajes y datos del artículo citados.",
    "<b>Metodología</b>: ficha técnica, glosario, limitaciones, trazabilidad y auditoría de la aplicación.",
]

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

RESUMEN_ACCESIBLE = [
    ("La pregunta",
     "¿Mide bien la tasa de desempleo cuánta gente en Nariño necesita más trabajo? El estudio compara Nariño con el país "
     "usando la Gran Encuesta Integrada de Hogares (GEIH) del DANE entre 2021 y 2025."),
    ("Lo que se encontró",
     "Nariño tiene menos desempleo que el país (6,0 % frente a 8,9 % en 2025), pero cuando se suman las personas que trabajan "
     "menos horas de las que quieren y quienes desean trabajar sin estar buscando, la subutilización de Nariño (LU4) es mayor: "
     "23,4 % frente a 19,2 %. La brecha cambia de signo según el indicador."),
    ("Por qué importa",
     "Entre el 73 % y el 78 % de las personas subutilizadas de Nariño no aparecen en la tasa de desempleo (2022–2025). "
     "La mayoría trabaja, pero menos horas de las que desea: la holgura está dentro del empleo, sobre todo en la zona rural."),
    ("Qué la explica",
     "Las diferencias de composición (escolaridad, informalidad, posición ocupacional) explican menos del 40 % de la brecha. "
     "La mayor parte queda sin explicar por las características observadas, lo que orienta la agenda de investigación."),
]

KPI_NOTA = "Cifras de 2025 salvo indicación. Fuente: artículo, Tablas 4 y 7; GEIH-DANE, cálculos de los autores."

RUBRICA = [
    ("Calidad de redacción y estilo académico", "10 %", "Textos de la app en tercera persona, sin juicios de valor; glosario de conceptos.", "Toda la app"),
    ("Estructura y coherencia del artículo", "10 %", "Navegación que sigue la estructura del artículo: problema → método → resultados → discusión.", "Inicio · Resultados"),
    ("Justificación, problema y marco teórico", "10 %", "Resumen accesible y definición de la gradación LU1–LU4 (OIT, 2013).", "Inicio · Metodología"),
    ("Estado del arte y confrontación de enfoques", "15 %", "Los tres enfoques confrontados se presentan por separado con sus resultados.", "Resultados (pestañas por enfoque)"),
    ("Desarrollo metodológico y resultados", "20 %", "Cifras trazables a las Tablas 4–7; auditoría de 145 verificaciones; datos descargables.", "Resultados · Metodología"),
    ("Discusión y conclusiones", "20 %", "Lectura interpretativa de cada gráfico y síntesis de hallazgos.", "Resultados · Asistente"),
    ("Normas editoriales, formato y extensión", "5 %", "Citas APA 7 en las notas y referencias del artículo.", "Metodología"),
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

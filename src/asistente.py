"""Asistente investigativo: recuperación híbrida sobre el artículo y los datos + redacción opcional con un LLM.

Flujo
-----
1. **Idioma.** Se detecta el idioma de la pregunta (español o inglés) y se busca primero en los pasajes de ese idioma.
2. **Seguimiento.** Una pregunta elíptica («¿y en Colombia?», «¿y en 2024?») se completa con la pregunta anterior: se
   conservan el indicador, el año, el territorio o el grupo que la nueva pregunta no cambia.
3. **Corpus.** Además de los pasajes del artículo (español e inglés) y las notas de la app, el índice incluye *fichas de
   datos* generadas desde los CSV del artículo: una por territorio y año (Tabla 4), por zona y sexo (Tabla 6), por
   población en la disimilitud, por modelo de Oaxaca-Blinder (Tabla 7), por fila de la validación con el DANE y por
   departamento del cálculo complementario, más un ranking departamental. Así las preguntas por una cifra concreta se
   responden con el valor exacto, no con un párrafo cercano.
4. **Recuperación.** BM25 (k1 = 1,5; b = 0,75) con raíces Snowball por idioma, sinónimos bilingües y un reordenamiento
   por entidades: las fichas cuyo año, territorio o grupo contradicen la pregunta se penalizan y las que coinciden se
   priorizan.
5. **Respuesta.** Con clave de API, un LLM redacta citando solo los pasajes recuperados (en el idioma de la pregunta). Sin
   clave, o si la llamada falla, la respuesta es extractiva: el valor exacto de la ficha cuando se pregunta por una cifra,
   o las frases que mejor coinciden. Las preguntas ajenas al artículo se rechazan por cobertura de la consulta.

La interfaz nunca depende de la clave ni de paquetes opcionales: sin `snowballstemmer` se usan raíces simples.
"""
from __future__ import annotations

import math
import os
import re
import unicodedata
from collections import Counter

try:                                             # raíces Snowball por idioma (opcional)
    import snowballstemmer
    _STEM = {"es": snowballstemmer.stemmer("spanish"), "en": snowballstemmer.stemmer("english")}
except Exception:                                # pragma: no cover - respaldo sin dependencia
    _STEM = {}

STOP = set("""a al algo ante antes como con contra cual cuales cuando de del desde donde dos e el ella ellas ellos en entre era es esa
ese eso esta este esto estos fue ha han hay la las le les lo los mas me mi muy no nos o otra otro para pero por que se ser si sin sobre
son su sus tambien te tiene un una uno unos y ya the of and to in is are for on with by as at be this that from or an it its which
was were what how why who does do funciona significa dime cuanto cuanta cuantos quien quienes porque fueron era segun
puede pueden vale valor cada tienen hace hacen tell me about much many did has have than""".split())
# Sinónimos (sobre texto normalizado, antes de la raíz): unifican términos entre idiomas y variantes de escritura.
SINONIMOS = {"lua1": "lu1", "lua2": "lu2", "lua3": "lu3", "lua4": "lu4", "lua": "lu", "desempleo": "desocupacion",
             "unemployment": "desocupacion", "underutilization": "subutilizacion", "underutilisation": "subutilizacion",
             "underemployment": "subempleo", "subocupacion": "subempleo", "subocupados": "subempleo", "subocupado": "subempleo",
             "blinder": "oaxaca", "disimilaridad": "disimilitud", "dissimilarity": "disimilitud", "latency": "latencia",
             "gap": "brecha", "women": "mujeres", "men": "hombres", "female": "mujeres", "male": "hombres",
             "rural": "rural", "urban": "cabecera", "urbana": "cabecera", "urbano": "cabecera",
             "compara": "contrasta", "comparar": "contrastar", "compare": "contrasta", "comparan": "contrastan"}

MESES_INDICADOR = {  # palabras de la pregunta → indicador de las fichas
    "lu1": "LU1", "desocupacion": "LU1", "lu2": "LU2", "lu3": "LU3", "lu4": "LU4", "latencia": "Latencia",
    "tgp": "TGP", "participacion": "TGP", "participation": "TGP", "to": "TO", "ocupacion": "TO", "employment": "TO",
}
GRUPOS = {"mujeres": "Mujeres", "hombres": "Hombres", "rural": "rural", "cabecera": "Cabecera", "dispers": "rural"}
SUPERLATIVO = re.compile(r"\b(mayor|menor|mas alta|mas alto|mas baja|mas bajo|maxim|minim|highest|lowest|largest|smallest|ranking|puesto)")
INTENCION_CIFRA = re.compile(r"\b(cuanto|cuanta|cual fue|cual es|cual era|valor|cifra|what was|what is the|how much|how high|value|porcentaje)\b")
DEFINICION = re.compile(r"^\s*(que es|que son|que mide|que significa|que se entiende|como se define|define|defina|what is (a |an |the )?[a-z0-9 -]{1,40}\??$|what are|what does|meaning of)")
# Palabras que apuntan a una sección del artículo → prefijo del título de la sección (español / inglés)
SECCIONES = [(r"\bconclusi", ("9.",)), (r"\b(aporte|aporta|contribu\w*|contribution|novedad)", ("9.", "1.")),
             (r"\bdiscusi|\bdiscussion", ("8.",)), (r"\b(metodolog\w*|methodolog\w*|diseno metodologico)", ("6.",)),
             (r"\bjustifica\w*|\brationale", ("2.",)), (r"\b(problema de investigacion|pregunta de investigacion|research question)", ("3.",)),
             (r"\bmarco teorico|\btheoretical", ("4.",)), (r"\b(estado del arte|literatura|state of the art|literature)", ("5.",)),
             (r"\bresultados\b|\bresults\b", ("7.",))]
SEGUIMIENTO = re.compile(r"^\s*(y|e|and|what about|how about|y para|y en|y de|y los|y las|y el|y la|tambien)\b")

NOTAS_APP = [
    {"sec": "Aplicación", "sub": "Equipo investigador", "kind": "app", "lang": "es",
     "text": "Equipo y roles: el equipo investigador lo integran Geovanny Andrés Betancourt Andrade, análisis de datos y modelamiento econométrico; "
             "Cristian Santiago Benítez Villota, revisión de literatura, marco conceptual y contextualización socioeconómica; "
             "Andrés Geovanny Acosta López, sistematización de indicadores laborales, redacción de resultados y síntesis de políticas. "
             "Asesor: Julio César Riascos Hermoza. Programa de Economía, Universidad de Nariño."},
    {"sec": "Aplicación", "sub": "Simulador de econometría planeativa", "kind": "app", "lang": "es",
     "text": "El simulador no reestima modelos. Parte de las contribuciones explicadas por variable de la descomposición de "
             "Oaxaca-Blinder (Tabla 7). Si se cierra una fracción s de la brecha de composición de una variable, el cambio de largo "
             "plazo en la probabilidad de Nariño es menos s por la contribución. La fracción está acotada entre 0 y 1, de modo que el "
             "efecto nunca supera el componente explicado. La trayectoria impulso-respuesta usa una vida media elegida por el usuario "
             "y el canal de inversión usa un traspaso ilustrativo elegido por el usuario: ninguno de esos parámetros es una estimación del artículo."},
    {"sec": "Aplicación", "sub": "Mapa departamental", "kind": "app", "lang": "es",
     "text": "El artículo compara Nariño con el total nacional. El mapa territorial representa los 32 departamentos y Bogotá con un "
             "cálculo complementario que usa el mismo protocolo auditado sobre los microdatos de la GEIH 2022; Nariño y el total nacional "
             "coinciden con la Tabla 4 del artículo. El mapa de calor tiene tres modos: nivel del indicador, diferencia de cada departamento "
             "frente a Nariño y diferencia frente al total nacional; incluye mini-mapas de LU1 a LU4 y una matriz de calor. Los nueve "
             "departamentos sin publicación anual del DANE (Arauca, Casanare, Putumayo, San Andrés, Amazonas, Guainía, Guaviare, Vaupés y "
             "Vichada) aparecen con color atenuado porque su muestra no es representativa del departamento."},
    {"sec": "Aplicación", "sub": "Glosario", "kind": "app", "lang": "es",
     "text": "LU1 (a veces escrito LUA 1) es la tasa de desocupación: desocupados sobre fuerza de trabajo. LU2 suma el subempleo por "
             "insuficiencia de horas. LU3 suma la fuerza de trabajo potencial. LU4 es la medida compuesta que suma ambos. La latencia es "
             "la proporción de la población subutilizada que la tasa de desocupación no registra: (SIH + FTP) / (D + SIH + FTP)."},
    {"sec": "Aplicación", "sub": "Glosario: índice de disimilitud", "kind": "app", "lang": "es",
     "text": "El índice de disimilitud de Duncan y Duncan (1955) resume en un valor entre cero y uno la diferencia de composición entre "
             "Nariño y el país en una variable. Se interpreta como la proporción de la población de Nariño que tendría que cambiar de "
             "categoría para igualar la distribución nacional. Es univariado y está sesgado al alza con celdas pequeñas."},
    {"sec": "Aplicación", "sub": "Glosario: descomposición de Oaxaca-Blinder", "kind": "app", "lang": "es",
     "text": "La descomposición de Oaxaca-Blinder para resultados binarios separa la brecha entre Nariño y el resto del país en la "
             "probabilidad de estar subutilizado en un componente explicado por diferencias en características observables y un "
             "componente no explicado. El modelo A estudia la subutilización en la fuerza de trabajo ampliada y el modelo B la "
             "subocupación por horas entre los ocupados; el detalle por variable usa las ponderaciones de Yun."},
    {"sec": "Aplicación", "sub": "Glosario: grupos de la subutilización", "kind": "app", "lang": "es",
     "text": "Los desocupados (D) no trabajaron, buscaron empleo y están disponibles. Los subocupados por insuficiencia de horas (SIH) "
             "trabajaron menos de un umbral, desean trabajar más y están disponibles. La fuerza de trabajo potencial (FTP) agrupa a "
             "quienes desean trabajar pero no cumplen una de las condiciones de búsqueda o disponibilidad; entra en LU3 y LU4, cuyo "
             "denominador es la fuerza de trabajo ampliada."},
    {"sec": "Application", "sub": "Glossary", "kind": "app", "lang": "en",
     "text": "LU1 is the unemployment rate: unemployed over the labor force. LU2 adds time-related underemployment. LU3 adds the "
             "potential labor force. LU4 is the composite measure that adds both. Latency is the share of the underutilized population "
             "that the unemployment rate does not capture: (TRU + PLF) / (U + TRU + PLF)."},
    {"sec": "Application", "sub": "Glossary: dissimilarity index", "kind": "app", "lang": "en",
     "text": "The Duncan and Duncan (1955) dissimilarity index summarizes, between zero and one, the difference in composition between "
             "Nariño and the country for one variable. It is read as the share of Nariño's population that would have to change "
             "category to match the national distribution."},
    {"sec": "Application", "sub": "Glossary: Oaxaca-Blinder decomposition", "kind": "app", "lang": "en",
     "text": "The Oaxaca-Blinder decomposition for binary outcomes splits the gap between Nariño and the rest of the country in the "
             "probability of being underutilized into a part explained by differences in observable characteristics and an "
             "unexplained part. Model A covers underutilization in the extended labor force and model B time-related "
             "underemployment among the employed."},
]


# --------------------------------------------------------------------------------------------- texto
def normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto.lower()).encode("ascii", "ignore").decode()
    texto = re.sub(r"\blua\s*([1-4])\b", r"lu\1", texto)
    return re.sub(r"\blu\s+([1-4])\b", r"lu\1", texto)


def raiz(palabra: str, idioma: str = "es") -> str:
    if palabra[:1].isdigit() or re.fullmatch(r"lu[1-4]", palabra):
        return palabra
    if idioma in _STEM:
        return _STEM[idioma].stemWord(palabra)
    for suf in ("aciones", "acion", "mente", "idades", "idad", "ciones", "cion", "es", "s"):
        if len(palabra) > len(suf) + 3 and palabra.endswith(suf):
            return palabra[: -len(suf)]
    return palabra


def _sin_tildes(w: str) -> str:
    return unicodedata.normalize("NFKD", w).encode("ascii", "ignore").decode()


def tokens(texto: str, idioma: str = "es") -> list[str]:
    """Palabras de contenido con raíz. La raíz se calcula sobre la palabra con tildes («validó» y «validación» → «valid»)."""
    texto = re.sub(r"\blu\s+a?\s*([1-4])\b", r"lu\1", re.sub(r"\blua\s*([1-4])\b", r"lu\1", texto.lower()))
    out = []
    for w in re.findall(r"[a-z0-9áéíóúüñ]+", texto):
        n = _sin_tildes(w)
        if len(n) < 2 or n in STOP:
            continue
        if n in SINONIMOS:
            out.append(raiz(SINONIMOS[n], idioma))
        else:
            out.append(_sin_tildes(raiz(w, idioma)))
    return out


def detectar_idioma(texto: str) -> str:
    """Español o inglés por marcas y palabras frecuentes. Ante la duda, español."""
    t = " " + re.sub(r"[^\wáéíóúñü]+", " ", texto.lower()) + " "
    if any(c in texto for c in "¿¡"):
        return "es"
    en = sum(t.count(f" {w} ") for w in ("the", "what", "is", "of", "how", "why", "which", "does", "in", "was", "are", "and", "who"))
    es = sum(t.count(f" {w} ") for w in ("el", "la", "que", "de", "en", "los", "las", "es", "fue", "por", "cual", "y", "del"))
    es += sum(c in texto.replace("Nariño", "") for c in "áéíóúñ")     # tildes fuera del nombre propio
    return "en" if en > es else "es"


# --------------------------------------------------------------------------------------------- entidades
def _num(v, dec: int = 2, idioma: str = "es") -> str:
    s = f"{float(v):.{dec}f}"
    return s.replace(".", ",") if idioma == "es" else s


def entidades(texto: str, departamentos: tuple[str, ...] = ()) -> dict:
    """Año, territorio, grupo, indicadores e intención (cifra o ranking) de una pregunta."""
    t = normalizar(texto)
    ent = {"anio": set(re.findall(r"\b(20[12]\d)\b", t)), "territorio": None, "grupo": None, "indicadores": set(),
           "ranking": bool(SUPERLATIVO.search(t)), "cifra": bool(INTENCION_CIFRA.search(t)) or bool(re.search(r"\b20[12]\d\b", t)),
           "definicion": bool(DEFINICION.search(t.lstrip("¿ "))),
           "app": bool(re.search(r"\b(simulador|mapa|equipo|integrantes|roles?|autores|aplicacion|app|asesor|simulator|team)\b", t)),
           "depto": bool(re.search(r"\bdepartament", t)),
           "tendencia": bool(re.search(r"\b(evolu\w*|tendencia|trayectoria|cambio|cambi\w+|en que ano|que ano|trend|over time|which year|entre 20[12]\d y 20[12]\d)", t)),
           "brecha": bool(re.search(r"\b(brecha|gap)\b", t)) or bool(re.search(r"\bdiferencia\b", t) and re.search(r"\b(narino|colombia|pais)\b", t)),
           "seccion": next((sec for patron, sec in SECCIONES if re.search(patron, t)), None),
           "estricta": bool(re.search(r"\b(estrict\w*|strict|cota inferior|lower bound)", t)),
           "territorios": [],
           "referencia": bool(re.search(r"\b(cit\w+|referencia\w*|bibliograf\w*|obra|fuente\w*|reference\w*|cited|source\w*)\b", t))}
    for d in sorted(departamentos, key=len, reverse=True):          # «Valle del Cauca» antes que «Cauca»
        nd = normalizar(d).split(",")[0]
        if nd and nd not in ("narino",) and re.search(rf"\b{re.escape(nd)}\b", t):
            ent["territorios"].append(d)
            t = re.sub(rf"\b{re.escape(nd)}\b", " ", t)
    if re.search(r"\bnarino\b", t):
        ent["territorios"].append("Nariño")
    if re.search(r"\b(colombia|nacional|pais|national|country)\b", t) and not re.search(r"resto del pais", t):
        ent["territorios"].append("Colombia")
    ent["territorio"] = ent["territorios"][0] if ent["territorios"] else None
    if ent["ranking"] and not ent["depto"] and not [x for x in ent["territorios"] if x not in ("Nariño", "Colombia")] \
            and ent["territorios"] and re.search(r"\b(ano|year|cuando|when)\b", t):
        ent["ranking"], ent["tendencia"] = False, True             # «¿en qué año fue más alta…?» es temporal
    for w, g in GRUPOS.items():
        if re.search(rf"\b{w}", t):
            ent["grupo"] = g
            break
    for w in re.findall(r"[a-z0-9]+", t):
        w = SINONIMOS.get(w, w)
        if w in MESES_INDICADOR:
            ent["indicadores"].add(MESES_INDICADOR[w])
    if re.search(r"subutilizacion compuesta|composite", t):
        ent["indicadores"].add("LU4")
    if re.search(r"\b(composicion|composition|corresponde a desocupados|proporcion de desocupados|share of unemployed)", t):
        ent["indicadores"] |= {"pct_D", "pct_SIH", "pct_FTP"}
    if ent["estricta"]:
        ent["indicadores"] = {f"{x}_estricta" if x in ("LU4", "Latencia") else x for x in ent["indicadores"]}
    return ent


def reformular(pregunta: str, anteriores: list[str], departamentos: tuple[str, ...] = ()) -> tuple[str, dict, bool]:
    """Completa una pregunta de seguimiento con la consulta anterior. Devuelve (consulta, entidades, reformulada).

    Es seguimiento si empieza con un conector («y…», «and…», «what about…») o si es breve y solo cambia un año, un
    territorio o un grupo sin nombrar un tema propio. `anteriores` debe contener las consultas ya interpretadas, para que
    las cadenas («¿y en 2024?» → «¿y en Colombia?») conserven el contexto.
    """
    ent = entidades(pregunta, departamentos)
    if not anteriores:
        return pregunta, ent, False
    n = normalizar(pregunta).lstrip("¿ ")
    contenido = [w for w in re.findall(r"[a-z0-9]+", n) if w not in STOP and len(w) > 1]
    cambia_algo = bool(ent["anio"] or ent["territorio"] or ent["grupo"])
    conector = bool(SEGUIMIENTO.search(n))
    tema_propio = bool(ent["indicadores"] or ent["ranking"]) or len(contenido) > 3
    if not ((conector and (cambia_algo or len(contenido) <= 3)) or (cambia_algo and not tema_propio and len(contenido) <= 3)):
        return pregunta, ent, False
    previa = anteriores[-1]
    ep = entidades(previa, departamentos)
    texto_prev = normalizar(previa)
    # Quita de la consulta anterior lo que la nueva reemplaza (año, territorio o grupo).
    if ent["anio"]:
        texto_prev = re.sub(r"\b20[12]\d\b", " ", texto_prev)
    if ent["territorio"] and ep["territorio"]:
        texto_prev = re.sub(rf"\b{re.escape(normalizar(ep['territorio']).split(',')[0])}\b", " ", texto_prev)
    if ent["grupo"] and ep["grupo"]:
        texto_prev = re.sub(r"\b(mujeres|hombres|women|men|rural|cabecera|urban\w*|centros poblados|disperso)\b", " ", texto_prev)
    fusion = {"anio": ent["anio"] or ep["anio"], "territorio": ent["territorio"] or ep["territorio"],
              "grupo": ent["grupo"] or ep["grupo"], "indicadores": ent["indicadores"] or ep["indicadores"],
              "ranking": ent["ranking"] or ep["ranking"], "cifra": ent["cifra"] or ep["cifra"], "definicion": False,
              "app": ent["app"] or ep["app"], "depto": ent["depto"] or ep["depto"],
              "tendencia": ent["tendencia"] or ep["tendencia"], "brecha": ent["brecha"] or ep["brecha"],
              "estricta": ent["estricta"] or ep["estricta"], "seccion": ent["seccion"] or ep["seccion"],
              "territorios": ent["territorios"] or ep["territorios"], "referencia": ent["referencia"]}
    return re.sub(r"\s+", " ", f"{pregunta} {texto_prev}").strip(), fusion, True


# --------------------------------------------------------------------------------------------- fichas de datos
ETIQ = {"es": {"TGP": "tasa global de participación (TGP)", "TO": "tasa de ocupación (TO)", "LU1": "LU1, tasa de desocupación",
               "LU2": "LU2, desocupación más subempleo por horas", "LU3": "LU3, desocupación más fuerza de trabajo potencial",
               "LU4": "LU4, subutilización compuesta", "Latencia": "latencia", "pct_SIH": "peso del subempleo por horas en la subutilización",
               "pct_D": "peso de los desocupados en la subutilización", "pct_FTP": "peso de la fuerza de trabajo potencial en la subutilización",
               "LU4_estricta": "LU4 con la cota estricta de la fuerza de trabajo potencial",
               "Latencia_estricta": "latencia con la cota estricta de la fuerza de trabajo potencial"},
        "en": {"TGP": "labor force participation rate (TGP)", "TO": "employment rate (TO)", "LU1": "LU1, unemployment rate",
               "LU2": "LU2, unemployment plus time-related underemployment", "LU3": "LU3, unemployment plus potential labor force",
               "LU4": "LU4, composite underutilization", "Latencia": "latency", "pct_SIH": "share of time-related underemployment in underutilization",
               "pct_D": "share of the unemployed in underutilization", "pct_FTP": "share of the potential labor force in underutilization",
               "LU4_estricta": "LU4 with the strict bound of the potential labor force",
               "Latencia_estricta": "latency with the strict bound of the potential labor force"}}


VARIABLES = {"es": {"SEXO": "sexo", "EDAD_GRUPO": "edad", "ESCOLARIDAD": "escolaridad", "ZONA": "zona", "ANIO": "año",
                   "RAMA": "rama de actividad", "POSICION": "posición ocupacional", "INFORMAL": "informalidad"},
             "en": {"SEXO": "sex", "EDAD_GRUPO": "age", "ESCOLARIDAD": "schooling", "ZONA": "area", "ANIO": "year",
                    "RAMA": "industry", "POSICION": "occupational status", "INFORMAL": "informality"}}


def _ficha(lang, sub, text, valores=None, **ent) -> dict:
    return {"sec": "Datos" if lang == "es" else "Data", "sub": sub, "kind": "dato", "lang": lang, "text": text,
            "valores": valores or {}, "ent": ent}


def construir_fichas(ind=None, zs=None, dis=None, oax=None, val=None, dep=None) -> list[dict]:
    """Pasajes breves y exactos generados desde los CSV del artículo (no agregan información nueva)."""
    F: list[dict] = []
    if ind is not None:
        for _, r in ind.iterrows():
            for lang in ("es", "en"):
                cols = [c for c in ("TGP", "TO", "LU1", "LU2", "LU3", "LU4", "Latencia", "pct_D", "pct_SIH", "pct_FTP",
                                    "LU4_estricta", "Latencia_estricta") if c in r and r[c] == r[c]]
                vals = {c: _num(r[c], 2, lang) + " %" for c in cols}
                partes = "; ".join(f"{ETIQ[lang][c]} {vals[c]}" for c in cols)
                extra = ""
                if r.get("Latencia") == r.get("Latencia"):
                    razon = r["Latencia"] / (100 - r["Latencia"])
                    extra += (f" Por cada persona desocupada, la tasa de desocupación deja sin registrar {_num(razon, 2)} personas "
                              f"subutilizadas (razón L / (1 − L))." if lang == "es" else
                              f" For each unemployed person, the unemployment rate leaves {_num(razon, 2, 'en')} underutilized people "
                              f"unrecorded (ratio L / (1 − L)).")
                if "PET" in r and r["PET"] == r["PET"]:
                    pet, sub = f"{int(round(r['PET'])):,}", f"{int(round(r['subutilizados'])):,}"
                    extra += (f" Población en edad de trabajar: {pet.replace(',', '.')} personas; población subutilizada: "
                              f"{sub.replace(',', '.')} personas." if lang == "es" else
                              f" Working-age population: {pet} people; underutilized population: {sub} people.")
                    vals["subutilizados"] = sub.replace(",", ".") if lang == "es" else sub
                txt = (f"{r['territorio']}, {int(r['anio'])} (Tabla 4 del artículo): {partes}.{extra}" if lang == "es" else
                       f"{r['territorio']}, {int(r['anio'])} (Table 4 of the article): {partes}.{extra}")
                F.append(_ficha(lang, f"Tabla 4 · {r['territorio']} {int(r['anio'])}", txt, vals,
                                territorio=r["territorio"], anio=str(int(r["anio"])), grupo=None))
        # Brecha Nariño − Colombia por año (Tabla 5)
        n = ind[ind["territorio"] == "Nariño"].set_index("anio")
        c = ind[ind["territorio"] == "Colombia"].set_index("anio")
        for anio in n.index.intersection(c.index):
            for lang in ("es", "en"):
                cols = ["LU1", "LU2", "LU3", "LU4", "Latencia"]
                vals = {k: ("+" if n.loc[anio, k] - c.loc[anio, k] > 0 else "") + _num(n.loc[anio, k] - c.loc[anio, k], 2, lang)
                        + (" puntos" if lang == "es" else " points") for k in cols}
                d1n, d1c = _num(n.loc[anio, "LU4"] - n.loc[anio, "LU1"], 2, lang), _num(c.loc[anio, "LU4"] - c.loc[anio, "LU1"], 2, lang)
                partes = "; ".join(f"{ETIQ[lang][k]} {vals[k]}" for k in cols)
                txt = (f"Brecha Nariño − Colombia en {anio} (Tabla 5, puntos porcentuales): {partes}. Diferencia LU4 − LU1: "
                       f"{d1n} puntos en Nariño y {d1c} en Colombia." if lang == "es" else
                       f"Nariño − Colombia gap in {anio} (Table 5, percentage points): {partes}. LU4 − LU1 difference: "
                       f"{d1n} points in Nariño and {d1c} in Colombia.")
                F.append(_ficha(lang, f"Tabla 5 · Brecha {anio}", txt, vals, territorio=None, anio=str(int(anio)), grupo=None, brecha=True))
        # Evolución de cada indicador por territorio
        for ter, g in ind.groupby("territorio"):
            g = g.set_index("anio").sort_index()
            for col in ("LU1", "LU2", "LU3", "LU4", "Latencia", "TGP", "TO"):
                for lang in ("es", "en"):
                    serie = "; ".join(f"{a} {_num(v, 2, lang)} %" for a, v in g[col].items())
                    amax, amin = int(g[col].idxmax()), int(g[col].idxmin())
                    cambio = g[col].iloc[-1] - g[col].iloc[0]
                    txt = (f"Evolución de {ETIQ[lang][col]} en {ter}, {g.index.min()}–{g.index.max()}: {serie}. Valor más alto en {amax} "
                           f"({_num(g.loc[amax, col], 2)} %) y más bajo en {amin} ({_num(g.loc[amin, col], 2)} %); cambio entre "
                           f"{g.index.min()} y {g.index.max()}: {_num(cambio, 2)} puntos. El año 2021 corresponde al marco muestral "
                           f"anterior y no es estrictamente comparable." if lang == "es" else
                           f"Evolution of {ETIQ[lang][col]} in {ter}, {g.index.min()}–{g.index.max()}: {serie}. Highest in {amax} "
                           f"({_num(g.loc[amax, col], 2, 'en')}%) and lowest in {amin} ({_num(g.loc[amin, col], 2, 'en')}%); change "
                           f"between {g.index.min()} and {g.index.max()}: {_num(cambio, 2, 'en')} points. 2021 belongs to the previous sampling frame.")
                    F.append(_ficha(lang, f"Evolución · {col} · {ter}", txt, {}, territorio=ter, anio=None, grupo=None, tendencia=col))
    if zs is not None:
        nombres = {"Cabecera": ("la cabecera (zona urbana)", "urban centers"), "Centros poblados y rural disperso":
                   ("los centros poblados y el rural disperso (zona rural)", "rural areas"), "Hombres": ("los hombres", "men"),
                   "Mujeres": ("las mujeres", "women")}
        for _, r in zs.iterrows():
            grupo = "rural" if "rural" in r["categoria"] else r["categoria"]
            for lang in ("es", "en"):
                cols = ["TGP", "TO", "LU1", "LU4", "Latencia"]
                vals = {c: _num(r[c], 1, lang) + " %" for c in cols}
                partes = "; ".join(f"{ETIQ[lang][c]} {vals[c]}" for c in cols)
                n_es, n_en = nombres.get(r["categoria"], (r["categoria"], r["categoria"]))
                txt = (f"Indicadores de {n_es} en {r['territorio']}, promedio anual 2022–2025 (Tabla 6): {partes}." if lang == "es"
                       else f"Indicators for {n_en} in {r['territorio']}, annual average 2022–2025 (Table 6): {partes}.")
                F.append(_ficha(lang, f"Tabla 6 · {r['categoria']} · {r['territorio']}", txt, vals,
                                territorio=r["territorio"], anio=None, grupo=grupo))
    if dis is not None:
        POB_EN = {"Ocupados": "the employed", "Subocupados por horas": "the time-related underemployed",
                  "Subutilizados (total)": "the underutilized (total)"}
        VAR_EN = {"Sexo": "sex", "Edad": "age", "Escolaridad": "schooling", "Rama de actividad": "industry",
                  "Informalidad (pensión)": "informality (pension)", "Posición ocupacional": "occupational status"}
        for (pob, per), g in dis.groupby(["poblacion", "periodo"], sort=False):
            for lang in ("es", "en"):
                partes = "; ".join(f"{(v.lower() if lang == 'es' else VAR_EN.get(v, v))} {_num(d, 2, lang)}" + (" (celdas pequeñas, indicativo)" if lang == "es" and c else
                                    " (small cells, indicative)" if c else "")
                                   for v, d, c in zip(g["variable"], g["D"], g["indicativo_celdas_pequenas"]))
                txt = (f"Índice de disimilitud Nariño–Colombia entre {pob.lower()}, {per}: {partes}." if lang == "es" else
                       f"Nariño–Colombia dissimilarity index among {POB_EN.get(pob, pob)}, {per}: {partes}.")
                F.append(_ficha(lang, f"Disimilitud · {pob}", txt, {}, territorio=None, anio=None, grupo=None))
    if oax is not None:
        o = oax[oax["especificacion"] == "logit"]
        for m, g in o.groupby("modelo"):
            v = dict(zip(g["componente"], g["valor_pp"]))
            exp = 100 * v["explicado"] / v["diferencia"]
            det = sorted(((k.replace("explicado_", ""), x) for k, x in v.items() if k.startswith("explicado_")), key=lambda z: -abs(z[1]))
            nombre = {"A": ("probabilidad de subutilización en la fuerza de trabajo ampliada", "probability of underutilization in the extended labor force"),
                      "B": ("probabilidad de subocupación por horas entre los ocupados", "probability of time-related underemployment among the employed")}[m]
            for lang in ("es", "en"):
                d = "; ".join(f"{VARIABLES[lang].get(k, k.lower())} {_num(x, 2, lang)}" for k, x in det)
                txt = (f"Oaxaca-Blinder, modelo {m} (Tabla 7, 2022–2025), {nombre[0]}: Nariño {_num(v['media_N'], 2)} % frente a "
                       f"{_num(v['media_R'], 2)} % en el resto del país; diferencia {_num(v['diferencia'], 2)} puntos; explicado por "
                       f"características {_num(v['explicado'], 2)} puntos ({_num(exp, 1)} %); no explicado {_num(v['no_explicado'], 2)} "
                       f"puntos ({_num(100 - exp, 1)} %). Aporte por variable al componente explicado (puntos): {d}." if lang == "es" else
                       f"Oaxaca-Blinder, model {m} (Table 7, 2022–2025), {nombre[1]}: Nariño {_num(v['media_N'], 2, 'en')}% vs "
                       f"{_num(v['media_R'], 2, 'en')}% in the rest of the country; gap {_num(v['diferencia'], 2, 'en')} points; explained by "
                       f"characteristics {_num(v['explicado'], 2, 'en')} points ({_num(exp, 1, 'en')}%); unexplained "
                       f"{_num(v['no_explicado'], 2, 'en')} points ({_num(100 - exp, 1, 'en')}%). Contribution by variable (points): {d}.")
                F.append(_ficha(lang, f"Tabla 7 · Modelo {m}", txt, {}, territorio=None, anio=None, grupo=None))
    if val is not None:
        for _, r in val.iterrows():
            txt = (f"Validación externa, {r['territorio']} {int(r['anio'])}: {r['indicador']} del artículo "
                   f"{_num(r['valor_articulo'], 2)} % frente a {_num(r['valor_dane'], 2)} % publicado por el DANE.")
            F.append(_ficha("es", f"Validación DANE · {r['territorio']} {int(r['anio'])}", txt,
                            {r["indicador"]: _num(r["valor_articulo"], 2) + " %"}, territorio=r["territorio"],
                            anio=str(int(r["anio"])), grupo=None, validacion=True))
    if dep is not None and len(dep):
        for anio, g in dep.groupby("anio"):
            for _, r in g.iterrows():
                cols = [c for c in ("TGP", "TO", "LU1", "LU2", "LU3", "LU4", "Latencia") if c in r]
                vals = {c: _num(r[c], 1) + " %" for c in cols}
                aviso = "" if r["publicacion_anual_dane"] else " Muestra no representativa del departamento (sin publicación anual del DANE)."
                txt = (f"{r['departamento']}, {int(anio)} (cálculo complementario del mapa con la GEIH, mismo protocolo del artículo): "
                       + "; ".join(f"{ETIQ['es'][c]} {vals[c]}" for c in cols) + "." + aviso)
                F.append(_ficha("es", f"Departamentos · {r['departamento']} {int(anio)}", txt, vals,
                                territorio=r["departamento"], anio=str(int(anio)), grupo=None, departamento=True))
            rep = g[g["publicacion_anual_dane"]]
            for col in ("LU4", "LU1", "Latencia"):
                o = rep.sort_values(col, ascending=False)
                pos = list(o["departamento"]).index("Nariño") + 1 if "Nariño" in set(o["departamento"]) else None
                top = ", ".join(f"{d} {_num(x, 1)} %" for d, x in zip(o["departamento"][:5], o[col][:5]))
                bot = ", ".join(f"{d} {_num(x, 1)} %" for d, x in zip(o["departamento"][::-1][:3], o[col][::-1][:3]))
                txt = (f"Ranking departamental de {ETIQ['es'][col]} en {int(anio)} (departamentos con publicación anual del DANE, "
                       f"cálculo complementario): valores más altos, {top}; más bajos, {bot}."
                       + (f" Nariño ocupa el puesto {pos} de {len(o)}." if pos else ""))
                F.append(_ficha("es", f"Ranking departamental · {col} {int(anio)}", txt, {}, territorio=None, anio=str(int(anio)),
                                grupo=None, ranking=col))
    for i, f in enumerate(F):
        f["id"] = f"dato-{i}"
    return F


def construir_conocimiento(contenido, ficha_tecnica: list[tuple[str, str]] | None = None) -> list[dict]:
    """Pasajes con el conocimiento propio de la app (src/contenido.py): glosario, hipótesis, enfoques, supuestos y
    limitaciones de cada enfoque, limitaciones declaradas, equipo con ORCID, cita y ficha técnica."""
    K: list[dict] = []

    def add(sub, text):
        K.append({"sec": "Conocimiento de la app", "sub": sub, "kind": "conocimiento", "lang": "es", "text": text})

    for termino, definicion in getattr(contenido, "GLOSARIO", {}).items():
        add(f"Glosario: {termino}", f"{termino}: {definicion}")
    if getattr(contenido, "HIPOTESIS", None):
        add("Hipótesis del estudio", "Hipótesis del estudio. " + " ".join(f"{h}: {t} Resultado: {r}" for h, t, r in contenido.HIPOTESIS))
    if getattr(contenido, "ENFOQUES", None):
        add("Tres enfoques metodológicos", "Los tres enfoques metodológicos confrontados en el artículo son: "
            + "; ".join(f"{k}: {v}" for k, v in contenido.ENFOQUES.items()))
    for fila in getattr(contenido, "CONFRONTACION", []):
        add(f"Confrontación de enfoques: {fila[0].lower()}", f"{fila[0]} de cada enfoque (Tabla 2 del artículo). Enfoque 1, indicadores LU1–LU4: "
            f"{fila[1]}. Enfoque 2, índice de disimilitud: {fila[2]}. Enfoque 3, Oaxaca-Blinder: {fila[3]}.")
    if getattr(contenido, "LIMITACIONES", None):
        add("Limitaciones del estudio", "Limitaciones declaradas del estudio: " + " ".join(f"({i}) {x}" for i, x in enumerate(contenido.LIMITACIONES, 1)))
    if getattr(contenido, "EQUIPO", None):
        add("Autores, roles y ORCID", "Autores del artículo y del equipo investigador: " + " ".join(
            f"{e['nombre']} (ORCID {e['orcid']}): {e['rol']}. {e['detalle']}" for e in contenido.EQUIPO)
            + f" Asesor: {getattr(contenido, 'ASESOR', '')}. {getattr(contenido, 'SEMINARIO', '')}, {getattr(contenido, 'INSTITUCION', '')}.")
    if getattr(contenido, "CITA", None):
        add("Cómo citar el artículo", "Para citar el artículo en APA 7: " + contenido.CITA.replace("*", ""))
    if ficha_tecnica:
        add("Ficha técnica del estudio", "Ficha técnica del estudio. " + " ".join(f"{t}: {x}" for t, x in ficha_tecnica))
    K += [dict(k, sec="App knowledge", kind="conocimiento", lang="en") for k in CONOCIMIENTO_EN]
    for i, k in enumerate(K):
        k["id"] = f"app-{i}"
    return K


# Traducción de los textos de src/contenido.py que más se consultan, para las preguntas en inglés.
CONOCIMIENTO_EN = [
    {"sub": "Study limitations", "text": "Declared limitations of the study: (1) Descriptive design of repeated cross-sections: it does "
     "not identify causal relationships. (2) Without public sample design variables, the indicators have no standard errors; those of "
     "the decomposition come from a household bootstrap that does not replicate the design. (3) The potential labor force can only be "
     "bounded by an interval (strict and broad bounds); the sign of the LU4 gap does not depend on the bound, its magnitude does. "
     "(4) 2021 belongs to the previous sampling frame and is not strictly comparable with 2022–2025. (5) Informality is approximated by "
     "not contributing to a pension."},
    {"sub": "Study hypotheses", "text": "Study hypotheses. H1: underutilization latency in Nariño is higher than the national one, so the "
     "departmental gap changes sign between LU1 and LU4 (consistent, approach 1). H2: dissimilarity between both populations is larger "
     "in labor-structure variables than in sociodemographic ones (consistent, approach 2). H3: most of the difference in the probability "
     "of underutilization between Nariño and the rest of the country is not explained by composition (consistent, approach 3)."},
    {"sub": "Three methodological approaches", "text": "The three methodological approaches compared in the article are: approach 1, "
     "LU1–LU4 indicators and latency (ILO, 2013), on how much underutilization exists and how much the unemployment rate misses; "
     "approach 2, the dissimilarity index (Duncan and Duncan, 1955), on the dimensions in which the populations differ; approach 3, "
     "the Oaxaca-Blinder decomposition (Fairlie, 2005; Yun, 2004, 2005), on how much of the gap is due to composition."},
]


DOMINIO = re.compile(r"\b(trabaj\w*|labor\w*|emple\w*|desemple\w*|desocup\w*|subutiliz\w*|underutiliz\w*|subempleo|underemploy\w*|"
                     r"informal\w*|ocupad\w*|ocupacion|salari\w*|ingres\w*|pobreza|narino|colombia|geih|dane|oit|ilo|lu[1-4]|latenci\w*|"
                     r"latency|brecha|gap|oaxaca|disimilitud|dissimilarity|articul\w*|article|estudio|study|investigacion|metodolog\w*|"
                     r"enfoque|hipotesis|resultado|conclusion\w*|limitacion\w*|autor\w*|politic\w*|polic\w*|mercado|economi\w*|"
                     r"departament\w*|region\w*|rural|mujeres|women|hombres|jovenes|simulador|mapa)\b")


def en_tema(texto: str) -> bool:
    """La pregunta trata del mercado laboral, del artículo o de la app (aunque la respuesta no esté en el corpus)."""
    return bool(DOMINIO.search(normalizar(texto)))


# --------------------------------------------------------------------------------------------- índice
class Indice:
    """BM25 (k1 = 1,5; b = 0,75) con raíces por idioma y reordenamiento por entidades, sin servicios externos."""

    def __init__(self, pasajes: list[dict]):
        self.pasajes = list(pasajes)                     # las referencias se indexan con peso menor (ver _ajuste)
        self.docs = [tokens(f"{p.get('sec', '')} {p.get('sub', '')} {p['text']}", p.get("lang") or "es") for p in self.pasajes]
        self.tf = [Counter(d) for d in self.docs]
        self.n = len(self.docs)
        self.avg = sum(len(d) for d in self.docs) / max(self.n, 1)
        df = Counter(t for d in self.docs for t in set(d))
        self.idf = {t: math.log(1 + (self.n - f + 0.5) / (f + 0.5)) for t, f in df.items()}
        self.departamentos = tuple(sorted({p["ent"]["territorio"] for p in self.pasajes
                                           if p.get("kind") == "dato" and p.get("ent", {}).get("departamento")}))

    def _ajuste(self, p: dict, ent: dict | None) -> float:
        """Multiplicador por coincidencia de entidades (solo fichas de datos)."""
        if p.get("kind") == "referencia":
            return 1.5 if ent and ent.get("referencia") else 0.35
        if ent and p.get("kind") == "conocimiento":
            if "Glosario" in p.get("sub", "") or "Glossary" in p.get("sub", ""):
                return 1.8 if ent.get("definicion") else 0.8
            if "citar" in p.get("sub", ""):
                return 1.5 if re.search(r"\b(citar|cito|cita el|cite)\b", " ".join(ent.get("_texto", []))) else 0.4
            return 1.3
        if ent and p.get("kind") == "app":
            if "Glos" in p.get("sub", ""):
                return 2.0 if ent.get("definicion") else 0.6
            return 1.0 if ent.get("app") else 0.6      # notas de funcionamiento: solo si se pregunta por la app
        if ent and ent.get("seccion") and p.get("kind") in ("texto", "nota"):
            return 2.2 if p.get("sec", "").startswith(ent["seccion"]) else 0.8    # la pregunta nombra una sección del artículo
        if ent and p.get("kind") == "texto" and re.match(r"(8|9)\. ", p.get("sec", "")) and not (ent["cifra"] or ent["anio"]):
            return 1.2                                  # discusión y conclusiones sintetizan los resultados
        if not ent or p.get("kind") != "dato":
            return 1.0
        e, m = p.get("ent", {}), 1.0
        if ent["ranking"]:
            m *= 2.5 if e.get("ranking") and (not ent["indicadores"] or e["ranking"] in ent["indicadores"]) else 0.5
        elif e.get("ranking"):
            m *= 0.4
        if e.get("tendencia"):
            return m * (3.0 if ent.get("tendencia") and (not ent["indicadores"] or e["tendencia"] in ent["indicadores"])
                        and (not ent["territorio"] or e.get("territorio") in ent["territorios"]) else 0.3)
        if ent.get("tendencia") and e.get("anio") and not e.get("departamento"):
            m *= 0.5
        if e.get("brecha"):
            m *= 3.0 if ent.get("brecha") else 0.5
        elif ent.get("brecha") and e.get("anio") and not e.get("departamento"):
            m *= 0.6
        if ent["anio"]:
            m *= 1.6 if e.get("anio") in ent["anio"] else (0.7 if e.get("anio") is None else 0.15)
        elif e.get("anio") and not e.get("departamento") and not e.get("ranking"):
            m *= 0.6                                    # ficha de un año concreto ante una pregunta sin año
        if ent["territorio"]:
            m *= 1.6 if e.get("territorio") in ent["territorios"] else (0.8 if e.get("territorio") is None else 0.2)
        elif e.get("territorio") == "Nariño":
            m *= 1.2                                    # sin territorio explícito, el sujeto del artículo es Nariño
        elif e.get("departamento"):
            m *= 0.5
        if e.get("departamento") and set(ent["territorios"]) <= {"Nariño", "Colombia"} and not ent.get("depto"):
            m *= 0.3                                    # la pregunta es por el artículo, no por el mapa departamental
        if ent["grupo"]:
            m *= 1.8 if e.get("grupo") == ent["grupo"] else 0.2
        elif e.get("grupo"):
            m *= 0.6
        if e.get("validacion") and not re.search(r"dane|valid", " ".join(ent.get("_texto", ""))):
            m *= 0.5
        if (ent["cifra"] or ent["indicadores"]) and not ent.get("definicion"):
            m *= 1.3
        return m

    def buscar(self, pregunta: str, k: int = 6, idioma: str | None = "es", ent: dict | None = None) -> tuple[list[dict], list[str]]:
        q = tokens(pregunta, idioma or detectar_idioma(pregunta))
        if ent is not None:
            ent = {**ent, "_texto": normalizar(pregunta).split()}
        puntajes = []
        for i, tf in enumerate(self.tf):
            if idioma and self.pasajes[i].get("lang") not in (idioma, None):
                continue
            s = 0.0
            for t in set(q):
                if t in tf:
                    f = tf[t]
                    s += self.idf[t] * f * 2.5 / (f + 1.5 * (0.25 + 0.75 * len(self.docs[i]) / self.avg))
            if s > 0:
                if self.pasajes[i].get("kind") == "app":     # notas breves de la app: definiciones y funcionamiento
                    s *= 1.3
                if ent is not None:
                    s *= self._ajuste(self.pasajes[i], ent)
                puntajes.append((s, i))
        puntajes.sort(reverse=True)
        vistos, hits = set(), []
        for s, i in puntajes:
            p = self.pasajes[i]
            clave = (p.get("sec"), p.get("sub"), p.get("kind"), p["text"][:60])
            if clave in vistos:
                continue
            vistos.add(clave)
            hits.append({**p, "puntaje": s})
            if len(hits) == k:
                break
        return hits, q

    def cobertura(self, q: list[str], pasaje: dict) -> float:
        """Proporción de la «masa» IDF de la pregunta presente en el pasaje (términos ausentes del corpus pesan el máximo)."""
        if not q:
            return 0.0
        maximo = max(self.idf.values()) if self.idf else 1.0
        ts = set(tokens(f"{pasaje.get('sec', '')} {pasaje.get('sub', '')} {pasaje['text']}", pasaje.get("lang") or "es"))
        total = sum(self.idf.get(t, maximo) for t in set(q))
        return sum(self.idf.get(t, maximo) for t in set(q) if t in ts) / total if total else 0.0

    def pertinente(self, q: list[str], hits: list[dict], minimo: float = 0.5, ent: dict | None = None) -> bool:
        """Pertinente si algún pasaje cubre la mitad de la masa IDF de la pregunta, o si la ficha mejor clasificada
        coincide con las entidades de la pregunta (territorio, año, grupo o ranking) y la pregunta pide un indicador."""
        hits = [h for h in hits if h.get("kind") != "referencia" or (ent and ent.get("referencia"))]
        if any(self.cobertura(q, h) >= minimo for h in hits):
            return True
        if ent and ent.get("_en_tema") and any(self.cobertura(q, h) >= 0.34 for h in hits[:3]):
            return True
        if ent and hits and hits[0].get("kind") == "dato" and (ent.get("indicadores") or ent.get("ranking")):
            e = hits[0].get("ent", {})
            return bool((ent.get("territorio") and e.get("territorio") == ent["territorio"])
                        or (ent.get("anio") and e.get("anio") in ent["anio"])
                        or (ent.get("grupo") and e.get("grupo") == ent["grupo"])
                        or (ent.get("ranking") and e.get("ranking")))
        return False


def indice_completo(datos, contenido) -> Indice:
    """Índice con todas las fuentes: artículo (ES/EN) y referencias, notas de la app, conocimiento de la app y fichas de datos."""
    fichas = construir_fichas(datos.indicadores(), datos.zona_sexo(), datos.disimilitud(), datos.oaxaca(),
                              datos.validacion(), datos.departamental())
    return Indice(datos.corpus() + NOTAS_APP + construir_conocimiento(contenido, getattr(contenido, "FICHA_TECNICA", None)) + fichas)


def consultar(indice: Indice, pregunta: str, anteriores: list[str] | None = None, k: int = 6, idioma: str = "auto") -> dict:
    """Orquesta la consulta: idioma, seguimiento, recuperación con entidades (una búsqueda por territorio cuando la pregunta
    compara dos), respaldo en el otro idioma y pertinencia. Devuelve también los pasajes más cercanos aunque no sean
    pertinentes y si la pregunta trata del tema, para que el modelo generativo pueda responder dudas generales."""
    lang = detectar_idioma(pregunta) if idioma == "auto" else idioma
    consulta, ent, reformulada = reformular(pregunta, anteriores or [], indice.departamentos)
    ent["_en_tema"] = en_tema(consulta)
    if reformulada and any(t not in indice.idf for t in tokens(pregunta, lang)):
        # el seguimiento introduce un término ajeno al corpus («¿y en Francia?»): no se completa con la anterior
        return {"hits": [], "cercanos": [], "q": tokens(pregunta, lang), "consulta": pregunta, "reformulada": False,
                "ent": ent, "idioma": lang, "en_tema": en_tema(pregunta)}

    def recuperar(lg):
        if len(ent["territorios"]) > 1 and not ent.get("brecha"):     # comparación: una búsqueda por territorio
            listas = [indice.buscar(consulta, k, lg, {**ent, "territorio": t, "territorios": [t]})[0] for t in ent["territorios"]]
            vistos, mezcla = set(), []
            for grupo in zip(*[lst + [None] * (k - len(lst)) for lst in listas]):
                for h in grupo:
                    if h and h["text"] not in vistos:
                        vistos.add(h["text"])
                        mezcla.append(h)
            return mezcla[:k], tokens(consulta, lg)
        return indice.buscar(consulta, k, lg, ent)

    hits, q = recuperar(lang)
    # Dos o más indicadores sin territorio ni año («¿qué diferencia hay entre LU3 y LU4?»): se agregan sus definiciones.
    if len([i for i in ent["indicadores"] if i.startswith("LU")]) >= 2 and not ent["territorios"] and not ent["anio"] \
            and not ent["brecha"] and re.search(r"\b(diferencia|difieren|distingue|versus|vs|differ\w*|que es|que son|define)\b", normalizar(pregunta)):
        defs = [p for p in indice.pasajes if p.get("kind") == "conocimiento" and p.get("lang") == "es"
                and re.match(rf"Glosario: ({'|'.join(sorted(ent['indicadores']))})\b", p.get("sub", ""))]
        if defs and lang == "es":
            hits = [dict(d, puntaje=0.0) for d in defs] + [h for h in hits if h["text"] not in {d["text"] for d in defs}][: max(k - len(defs), 0)]
            ent["definiciones"] = len(defs)
    cercanos = hits
    if not (hits and indice.pertinente(q, hits, ent=ent)):
        otro = "en" if lang == "es" else "es"
        h2, q2 = recuperar(otro)
        estricto = {**ent, "_en_tema": False}           # en el otro idioma se exige la cobertura completa
        if h2 and indice.pertinente(q2, h2, ent=estricto):
            hits, q, lang = h2, q2, otro
        else:
            hits = []
    return {"hits": hits, "cercanos": cercanos, "q": q, "consulta": consulta, "reformulada": reformulada, "ent": ent,
            "idioma": lang, "en_tema": ent["_en_tema"]}


def etiqueta(p: dict) -> str:
    return " › ".join(x for x in (p.get("sec"), p.get("sub")) if x)


def respuesta_extractiva(hits: list[dict], q: list[str], max_frases: int = 4, ent: dict | None = None, idioma: str = "es") -> str:
    """Respuesta textual con cita [n].

    - Ficha de datos en primer lugar y la pregunta nombra un indicador: el valor exacto de la ficha.
    - Nota de la aplicación o ficha sin indicador explícito: el pasaje completo.
    - En otro caso: las frases de los pasajes con más términos de la pregunta, en el orden de los pasajes.
    """
    if not hits:
        return ""
    top = hits[0]
    if ent and len(ent.get("territorios", [])) > 1 and ent.get("indicadores") and not ent.get("brecha"):
        filas, vistos = [], set()                       # comparación entre territorios con el valor de cada ficha
        for p in hits:
            e = p.get("ent", {})
            if p.get("kind") == "dato" and e.get("territorio") in ent["territorios"] and e.get("territorio") not in vistos \
                    and (not ent["anio"] or e.get("anio") in ent["anio"]) and not e.get("tendencia"):
                pedidos = [c for c in sorted(ent["indicadores"]) if c in p.get("valores", {})]
                if pedidos:
                    vistos.add(e["territorio"])
                    lugar = p["sub"].split(" · ", 1)[-1]
                    filas.append(f"{lugar}: " + "; ".join(f"{c} {p['valores'][c]}" for c in pedidos) + f" [{hits.index(p) + 1}]")
        if len(filas) > 1:
            return ("Comparación: " if idioma == "es" else "Comparison: ") + " · ".join(filas) + "."
    if ent and ent.get("definiciones", 0) >= 2:
        return " ".join(f"{h['text']} [{j + 1}]" for j, h in enumerate(hits[: ent["definiciones"]]))
    if top.get("kind") == "dato" and ent and ent.get("indicadores") and top.get("valores"):
        pedidos = [c for c in ("TGP", "TO", "LU1", "LU2", "LU3", "LU4", "Latencia", "pct_D", "pct_SIH", "pct_FTP", "LU4_estricta",
                               "Latencia_estricta") if c in ent["indicadores"] and c in top["valores"]]
        if pedidos:
            lugar = top["sub"].split(" · ", 1)[-1]
            et = ETIQ.get(idioma, ETIQ["es"])
            cifras = "; ".join(f"{et[c]}: {top['valores'][c]}" for c in pedidos)
            return f"{lugar} — {cifras}. [1] {'Ficha completa' if idioma == 'es' else 'Full record'}: {top['text']} [1]"
    if top.get("kind") in ("app", "dato", "conocimiento", "referencia"):
        return f"{top['text']} [1]"
    qs, cand = set(q), []
    for j, p in enumerate(hits):
        texto = p["text"].replace("et al.", "et al․")              # evita cortar la frase en «et al.»
        # corta en «. » seguido de mayúscula, para no partir decimales en inglés (4.40) ni abreviaturas
        for k, frase in enumerate(re.split(r"(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÑ¿(«])", texto)):
            frase = frase.replace("․", ".").strip()
            if len(frase) < 25:
                continue
            ts = tokens(frase, p.get("lang") or "es")
            comunes = len(qs & set(ts))
            if comunes:
                peso = {"texto": 1.0, "app": 1.1, "dato": 1.1, "nota": 0.35, "ecuación": 0.5}.get(p.get("kind"), 0.3)
                cand.append((peso * (comunes / math.sqrt(len(ts) + 4)) + 0.02 * (len(hits) - j), j, k, frase))
    cand.sort(reverse=True)
    umbral = 0.45 * cand[0][0] if cand else 0
    elegidas, vistas = [], set()
    for sc, j, k, f in cand:
        if sc < umbral:
            break
        if f[:60] in vistas:
            continue
        vistas.add(f[:60])
        elegidas.append((j, k, f))
        if len(elegidas) == max_frases:
            break
    elegidas.sort()
    return " ".join(f"{f} [{j + 1}]" for j, _, f in elegidas)


# --------------------------------------------------------------------------------------------- LLM
def clave_api(secretos) -> str | None:
    try:
        if secretos is not None and "ANTHROPIC_API_KEY" in secretos:
            return str(secretos["ANTHROPIC_API_KEY"])
    except Exception:                      # st.secrets lanza error si no existe secrets.toml
        pass
    return os.environ.get("ANTHROPIC_API_KEY")


def modelo_api(secretos) -> str:
    try:
        if secretos is not None and "ANTHROPIC_MODEL" in secretos:
            return str(secretos["ANTHROPIC_MODEL"])
    except Exception:
        pass
    return os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-5-5")


INSTRUCCIONES = """Eres el asistente investigativo (modelo RAG) de una aplicación que presenta el artículo «Subutilización de la
fuerza de trabajo en Nariño y Colombia (2021–2025)» de la Universidad de Nariño. Recibes PASAJES numerados recuperados del
artículo, de sus tablas (fichas de datos) y de la documentación de la app. Reglas:
- Responde en el idioma de la pregunta (español o inglés), en tercera persona, sin adjetivos valorativos y con la extensión que
  la pregunta requiera (de una frase a tres párrafos breves). Usa listas solo si la pregunta pide varios elementos.
- Basa la respuesta en los PASAJES y cita cada afirmación tomada de ellos con [n]. Puedes combinar varios pasajes, comparar
  cifras y explicar su significado económico.
- Copia las cifras tal como aparecen en los pasajes. Si comparas dos cifras puedes indicar la diferencia, pero no inventes
  cifras que no estén en los pasajes. Los pasajes de tipo «dato» son fichas generadas desde las tablas del artículo.
- Si la pregunta trata del mercado laboral, de la subutilización o de la metodología pero los pasajes no la responden del todo,
  puedes completar con conocimiento general de economía laboral, en una frase o dos marcadas al inicio con «Fuera del
  artículo:», sin cifras sobre Nariño o Colombia que no estén en los pasajes.
- Si la pregunta no tiene relación con el tema, responde en una frase que esa información no está en el artículo.
- Los datos departamentales son un cálculo complementario de la app, no del artículo; dilo cuando los uses.
- Los parámetros del simulador (vida media, traspaso de inversión) son supuestos del usuario, no estimaciones."""


def _mensajes(pregunta: str, hits: list[dict], historial: list[dict], aviso: str = "") -> list[dict]:
    pasajes = "\n\n".join(f"[{j + 1}] ({etiqueta(p)} · {p.get('kind', 'texto')})\n{p['text']}" for j, p in enumerate(hits)) or "(ninguno)"
    mensajes = [{"role": m["role"], "content": m["content"]} for m in historial[-4:] if m.get("content")]
    while mensajes and mensajes[0]["role"] != "user":   # la conversación debe empezar por el usuario
        mensajes.pop(0)
    if mensajes and mensajes[-1]["role"] == "user":     # y alternar roles antes de la nueva pregunta
        mensajes.pop()
    mensajes.append({"role": "user", "content": f"PASAJES:\n{pasajes}\n\n{aviso}PREGUNTA: {pregunta}"})
    return mensajes


def redactar_con_llm(pregunta: str, hits: list[dict], historial: list[dict], clave: str, modelo: str, aviso: str = "") -> str:
    """Llama a la API de Anthropic. Lanza la excepción al llamador, que decide el respaldo."""
    import anthropic                                   # importación diferida: la app funciona sin el paquete

    cliente = anthropic.Anthropic(api_key=clave)
    r = cliente.messages.create(model=modelo, max_tokens=900, system=INSTRUCCIONES, messages=_mensajes(pregunta, hits, historial, aviso))
    return "".join(b.text for b in r.content if getattr(b, "type", "") == "text").strip()


def redactar_con_llm_stream(pregunta: str, hits: list[dict], historial: list[dict], clave: str, modelo: str, aviso: str = ""):
    """Versión en flujo (para st.write_stream): entrega el texto a medida que se genera."""
    import anthropic

    cliente = anthropic.Anthropic(api_key=clave)
    with cliente.messages.stream(model=modelo, max_tokens=900, system=INSTRUCCIONES,
                                 messages=_mensajes(pregunta, hits, historial, aviso)) as s:
        yield from s.text_stream


AVISO_SIN_PASAJES = ("NOTA: ningún pasaje responde directamente la pregunta; los anteriores son los más cercanos. Si la pregunta "
                     "es del tema, responde con conocimiento general marcado «Fuera del artículo:» e indica qué parte del artículo "
                     "se relaciona; si no es del tema, dilo en una frase.\n\n")


def componentes_corpus(indice: Indice) -> list[dict]:
    """Composición del corpus indexado por fuente e idioma (para la página del modelo RAG)."""
    nombres = {"texto": "Artículo · texto", "tabla": "Artículo · tablas", "nota": "Artículo · notas de tablas y figuras",
               "ecuación": "Artículo · ecuaciones", "metadatos": "Artículo · título y palabras clave", "referencia": "Artículo · referencias",
               "dato": "Fichas de datos (generadas desde los CSV)", "conocimiento": "Conocimiento de la app (glosario, hipótesis, limitaciones…)",
               "app": "Notas de funcionamiento de la app"}
    conteo = Counter((nombres.get(p.get("kind"), p.get("kind")), p.get("lang") or "—") for p in indice.pasajes)
    fuentes = sorted({f for f, _ in conteo})
    return [{"Fuente": f, "Español": conteo.get((f, "es"), 0), "Inglés": conteo.get((f, "en"), 0),
             "Total": conteo.get((f, "es"), 0) + conteo.get((f, "en"), 0) + conteo.get((f, "—"), 0)} for f in fuentes]

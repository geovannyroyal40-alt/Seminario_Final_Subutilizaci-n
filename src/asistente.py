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
             "rural": "rural", "urban": "cabecera", "urbana": "cabecera", "urbano": "cabecera"}

MESES_INDICADOR = {  # palabras de la pregunta → indicador de las fichas
    "lu1": "LU1", "desocupacion": "LU1", "lu2": "LU2", "lu3": "LU3", "lu4": "LU4", "latencia": "Latencia",
    "tgp": "TGP", "participacion": "TGP", "participation": "TGP", "to": "TO", "ocupacion": "TO", "employment": "TO",
}
GRUPOS = {"mujeres": "Mujeres", "hombres": "Hombres", "rural": "rural", "cabecera": "Cabecera", "dispers": "rural"}
SUPERLATIVO = re.compile(r"\b(mayor|menor|mas alta|mas alto|mas baja|mas bajo|maxim|minim|highest|lowest|largest|smallest|ranking|puesto)")
INTENCION_CIFRA = re.compile(r"\b(cuanto|cuanta|cual fue|cual es|cual era|valor|cifra|what was|what is the|how much|how high|value|porcentaje)\b")
DEFINICION = re.compile(r"^\s*(que es|que son|que mide|que significa|que se entiende|como se define|define|defina|what is (a |an |the )?[a-z0-9 -]{1,40}\??$|what are|what does|meaning of)")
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
           "depto": bool(re.search(r"\bdepartament", t))}
    for d in sorted(departamentos, key=len, reverse=True):          # «Valle del Cauca» antes que «Cauca»
        nd = normalizar(d).split(",")[0]
        if nd and re.search(rf"\b{re.escape(nd)}\b", t) and nd not in ("narino",):
            ent["territorio"] = d
            break
    if ent["territorio"] is None:
        if re.search(r"\bnarino\b", t):
            ent["territorio"] = "Nariño"
        elif re.search(r"\b(colombia|nacional|pais|national|country)\b", t):
            ent["territorio"] = "Colombia"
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
              "app": ent["app"] or ep["app"], "depto": ent["depto"] or ep["depto"]}
    return re.sub(r"\s+", " ", f"{pregunta} {texto_prev}").strip(), fusion, True


# --------------------------------------------------------------------------------------------- fichas de datos
ETIQ = {"es": {"TGP": "tasa global de participación (TGP)", "TO": "tasa de ocupación (TO)", "LU1": "LU1, tasa de desocupación",
               "LU2": "LU2, desocupación más subempleo por horas", "LU3": "LU3, desocupación más fuerza de trabajo potencial",
               "LU4": "LU4, subutilización compuesta", "Latencia": "latencia", "pct_SIH": "peso del subempleo por horas en la subutilización"},
        "en": {"TGP": "labor force participation rate (TGP)", "TO": "employment rate (TO)", "LU1": "LU1, unemployment rate",
               "LU2": "LU2, unemployment plus time-related underemployment", "LU3": "LU3, unemployment plus potential labor force",
               "LU4": "LU4, composite underutilization", "Latencia": "latency", "pct_SIH": "share of time-related underemployment in underutilization"}}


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
                cols = [c for c in ("TGP", "TO", "LU1", "LU2", "LU3", "LU4", "Latencia", "pct_SIH") if c in r and r[c] == r[c]]
                vals = {c: _num(r[c], 2, lang) + " %" for c in cols}
                partes = "; ".join(f"{ETIQ[lang][c]} {vals[c]}" for c in cols)
                txt = (f"{r['territorio']}, {int(r['anio'])} (Tabla 4 del artículo): {partes}." if lang == "es" else
                       f"{r['territorio']}, {int(r['anio'])} (Table 4 of the article): {partes}.")
                F.append(_ficha(lang, f"Tabla 4 · {r['territorio']} {int(r['anio'])}", txt, vals,
                                territorio=r["territorio"], anio=str(int(r["anio"])), grupo=None))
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


# --------------------------------------------------------------------------------------------- índice
class Indice:
    """BM25 (k1 = 1,5; b = 0,75) con raíces por idioma y reordenamiento por entidades, sin servicios externos."""

    def __init__(self, pasajes: list[dict]):
        self.pasajes = [p for p in pasajes if p.get("kind") not in ("referencia",)]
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
        if ent and p.get("kind") == "app":
            if "Glos" in p.get("sub", ""):
                return 2.0 if ent.get("definicion") else 0.6
            return 1.0 if ent.get("app") else 0.6      # notas de funcionamiento: solo si se pregunta por la app
        if ent and p.get("kind") == "texto" and re.match(r"(8|9)\. ", p.get("sec", "")) and not (ent["cifra"] or ent["anio"]):
            return 1.2                                  # discusión y conclusiones sintetizan los resultados
        if not ent or p.get("kind") != "dato":
            return 1.0
        e, m = p.get("ent", {}), 1.0
        if ent["ranking"]:
            m *= 2.5 if e.get("ranking") and (not ent["indicadores"] or e["ranking"] in ent["indicadores"]) else 0.5
        elif e.get("ranking"):
            m *= 0.4
        if ent["anio"]:
            m *= 1.6 if e.get("anio") in ent["anio"] else (0.7 if e.get("anio") is None else 0.15)
        elif e.get("anio") and not e.get("departamento") and not e.get("ranking"):
            m *= 0.6                                    # ficha de un año concreto ante una pregunta sin año
        if ent["territorio"]:
            m *= 1.6 if e.get("territorio") == ent["territorio"] else (0.8 if e.get("territorio") is None else 0.2)
        elif e.get("territorio") == "Nariño":
            m *= 1.2                                    # sin territorio explícito, el sujeto del artículo es Nariño
        elif e.get("departamento"):
            m *= 0.5
        if e.get("departamento") and ent["territorio"] in ("Nariño", "Colombia") and not ent.get("depto"):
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
        if any(self.cobertura(q, h) >= minimo for h in hits):
            return True
        if ent and hits and hits[0].get("kind") == "dato" and (ent.get("indicadores") or ent.get("ranking")):
            e = hits[0].get("ent", {})
            return bool((ent.get("territorio") and e.get("territorio") == ent["territorio"])
                        or (ent.get("anio") and e.get("anio") in ent["anio"])
                        or (ent.get("grupo") and e.get("grupo") == ent["grupo"])
                        or (ent.get("ranking") and e.get("ranking")))
        return False


def consultar(indice: Indice, pregunta: str, anteriores: list[str] | None = None, k: int = 6, idioma: str = "auto") -> dict:
    """Orquesta la consulta: idioma, seguimiento, recuperación con entidades, respaldo en el otro idioma y pertinencia."""
    lang = detectar_idioma(pregunta) if idioma == "auto" else idioma
    consulta, ent, reformulada = reformular(pregunta, anteriores or [], indice.departamentos)
    if reformulada and any(t not in indice.idf for t in tokens(pregunta, lang)):
        # el seguimiento introduce un término ajeno al corpus («¿y en Francia?»): no se completa con la anterior
        return {"hits": [], "q": tokens(pregunta, lang), "consulta": pregunta, "reformulada": False, "ent": ent, "idioma": lang}
    hits, q = indice.buscar(consulta, k, lang, ent)
    if not (hits and indice.pertinente(q, hits, ent=ent)):
        otro = "en" if lang == "es" else "es"
        h2, q2 = indice.buscar(consulta, k, otro, ent)
        if h2 and indice.pertinente(q2, h2, ent=ent):
            hits, q, lang = h2, q2, otro
        else:
            hits = []
    return {"hits": hits, "q": q, "consulta": consulta, "reformulada": reformulada, "ent": ent, "idioma": lang}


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
    if top.get("kind") == "dato" and ent and ent.get("indicadores") and top.get("valores"):
        pedidos = [c for c in ("TGP", "TO", "LU1", "LU2", "LU3", "LU4", "Latencia") if c in ent["indicadores"] and c in top["valores"]]
        if pedidos:
            lugar = top["sub"].split(" · ", 1)[-1]
            et = ETIQ.get(idioma, ETIQ["es"])
            cifras = "; ".join(f"{et[c]}: {top['valores'][c]}" for c in pedidos)
            return f"{lugar} — {cifras}. [1] {'Ficha completa' if idioma == 'es' else 'Full record'}: {top['text']} [1]"
    if top.get("kind") in ("app", "dato"):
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


INSTRUCCIONES = """Eres el asistente investigativo de una aplicación que presenta el artículo «Subutilización de la fuerza de
trabajo en Nariño y Colombia (2021–2025)» de la Universidad de Nariño. Reglas:
- Responde en el idioma de la pregunta (español o inglés), en uno a tres párrafos breves, en tercera persona y sin adjetivos valorativos.
- Usa EXCLUSIVAMENTE la información de los PASAJES numerados y cita cada afirmación con [n].
- Los pasajes de tipo «dato» son fichas generadas desde las tablas del artículo: úsalos para las cifras exactas.
- Copia las cifras tal como aparecen; no calcules cifras nuevas ni uses conocimiento externo.
- Si los pasajes no contienen la respuesta, dilo en una frase: «Esa información no está en el artículo».
- Los datos departamentales son un cálculo complementario de la app, no del artículo; dilo cuando los uses.
- Los parámetros del simulador (vida media, traspaso de inversión) son supuestos del usuario, no estimaciones."""


def _mensajes(pregunta: str, hits: list[dict], historial: list[dict]) -> list[dict]:
    pasajes = "\n\n".join(f"[{j + 1}] ({etiqueta(p)} · {p.get('kind', 'texto')})\n{p['text']}" for j, p in enumerate(hits))
    mensajes = [{"role": m["role"], "content": m["content"]} for m in historial[-4:] if m.get("content")]
    while mensajes and mensajes[0]["role"] != "user":   # la conversación debe empezar por el usuario
        mensajes.pop(0)
    if mensajes and mensajes[-1]["role"] == "user":     # y alternar roles antes de la nueva pregunta
        mensajes.pop()
    mensajes.append({"role": "user", "content": f"PASAJES:\n{pasajes}\n\nPREGUNTA: {pregunta}"})
    return mensajes


def redactar_con_llm(pregunta: str, hits: list[dict], historial: list[dict], clave: str, modelo: str) -> str:
    """Llama a la API de Anthropic. Lanza la excepción al llamador, que decide el respaldo."""
    import anthropic                                   # importación diferida: la app funciona sin el paquete

    cliente = anthropic.Anthropic(api_key=clave)
    r = cliente.messages.create(model=modelo, max_tokens=700, system=INSTRUCCIONES, messages=_mensajes(pregunta, hits, historial))
    return "".join(b.text for b in r.content if getattr(b, "type", "") == "text").strip()


def redactar_con_llm_stream(pregunta: str, hits: list[dict], historial: list[dict], clave: str, modelo: str):
    """Versión en flujo (para st.write_stream): entrega el texto a medida que se genera."""
    import anthropic

    cliente = anthropic.Anthropic(api_key=clave)
    with cliente.messages.stream(model=modelo, max_tokens=700, system=INSTRUCCIONES,
                                 messages=_mensajes(pregunta, hits, historial)) as s:
        yield from s.text_stream

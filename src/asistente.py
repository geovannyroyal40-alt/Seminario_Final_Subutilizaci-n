"""Asistente investigativo: recuperación BM25 sobre el artículo + redacción opcional con un LLM.

Flujo
-----
1. La pregunta se normaliza (minúsculas, sin tildes, raíces simples, sinónimos como «LUA 1» → LU1).
2. BM25 recupera los pasajes más pertinentes del artículo (español e inglés) y de las notas de la app
   (roles, simulador, mapa).
3. Si hay clave de API (`ANTHROPIC_API_KEY` en `st.secrets` o en el entorno), un LLM redacta la respuesta
   citando solo esos pasajes. Si no hay clave, o la llamada falla, se entrega una respuesta extractiva:
   las frases de los pasajes que mejor coinciden con la pregunta. La interfaz nunca depende de la clave.
"""
from __future__ import annotations

import math
import os
import re
import unicodedata
from collections import Counter

STOP = set("""a al algo ante antes como con contra cual cuales cuando de del desde donde dos e el ella ellas ellos en entre era es esa
ese eso esta este esto estos fue ha han hay la las le les lo los mas me mi muy no nos o otra otro para pero por que se ser si sin sobre
son su sus tambien te tiene un una uno unos y ya the of and to in is are for on with by as at be this that from or an it its which
was were what how why who does do funciona significa dime cuanto cuanta cuantos quien quienes cual cuales como porque
puede pueden hay vale valor cada tiene tienen hace hacen""".split())
SINONIMOS = {"lua1": "lu1", "lua2": "lu2", "lua3": "lu3", "lua4": "lu4", "lua": "lu", "desempleo": "desocupacion",
             "unemployment": "desocupacion", "underutilization": "subutilizacion", "underemployment": "subempleo",
             "subocupacion": "subempleo", "subocupados": "subempleo", "oaxaca": "oaxaca", "blinder": "oaxaca",
             "disimilaridad": "disimilitud", "dissimilarity": "disimilitud", "latency": "latencia"}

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
]


def normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto.lower()).encode("ascii", "ignore").decode()
    texto = re.sub(r"\blua\s*([1-4])\b", r"lu\1", texto)
    return re.sub(r"\blu\s+([1-4])\b", r"lu\1", texto)


def raiz(palabra: str) -> str:
    for suf in ("aciones", "acion", "mente", "idades", "idad", "ciones", "cion", "es", "s"):
        if len(palabra) > len(suf) + 3 and palabra.endswith(suf):
            return palabra[: -len(suf)]
    return palabra


def tokens(texto: str) -> list[str]:
    out = []
    for w in re.findall(r"[a-z0-9]+", normalizar(texto)):
        if len(w) < 2 or w in STOP:
            continue
        out.append(raiz(SINONIMOS.get(w, w)))
    return out


class Indice:
    """BM25 (k1 = 1,5; b = 0,75) sin dependencias externas."""

    def __init__(self, pasajes: list[dict]):
        self.pasajes = [p for p in pasajes if p.get("kind") not in ("referencia",)]
        self.docs = [tokens(f"{p.get('sec', '')} {p.get('sub', '')} {p['text']}") for p in self.pasajes]
        self.tf = [Counter(d) for d in self.docs]
        self.n = len(self.docs)
        self.avg = sum(len(d) for d in self.docs) / max(self.n, 1)
        df = Counter(t for d in self.docs for t in set(d))
        self.idf = {t: math.log(1 + (self.n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def buscar(self, pregunta: str, k: int = 6, idioma: str | None = "es") -> tuple[list[dict], list[str]]:
        q = tokens(pregunta)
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
        ts = set(tokens(f"{pasaje.get('sec', '')} {pasaje.get('sub', '')} {pasaje['text']}"))
        total = sum(self.idf.get(t, maximo) for t in set(q))
        return sum(self.idf.get(t, maximo) for t in set(q) if t in ts) / total if total else 0.0

    def pertinente(self, q: list[str], hits: list[dict], minimo: float = 0.5) -> bool:
        return any(self.cobertura(q, h) >= minimo for h in hits[:3])


def etiqueta(p: dict) -> str:
    return " › ".join(x for x in (p.get("sec"), p.get("sub")) if x)


def respuesta_extractiva(hits: list[dict], q: list[str], max_frases: int = 4) -> str:
    """Frases de los pasajes con más términos de la pregunta, en el orden de los pasajes, con cita [n].

    Si el pasaje mejor clasificado es una nota de la aplicación (roles, simulador, mapa, glosario), se devuelve completa.
    """
    if hits and hits[0].get("kind") == "app":
        return f"{hits[0]['text']} [1]"
    qs, cand = set(q), []
    for j, p in enumerate(hits):
        texto = p["text"].replace("et al.", "et al\u2024")              # evita cortar la frase en «et al.»
        for k, frase in enumerate(re.findall(r"[^.!?]+(?:[.!?]+|$)", texto)):
            frase = frase.replace("\u2024", ".")
            frase = frase.strip()
            if len(frase) < 25:
                continue
            ts = tokens(frase)
            comunes = len(qs & set(ts))
            if comunes:
                peso = {"texto": 1.0, "app": 1.1, "nota": 0.35, "ecuación": 0.5}.get(p.get("kind"), 0.3)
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
- Responde en español, en uno a tres párrafos breves, en tercera persona y sin adjetivos valorativos.
- Usa EXCLUSIVAMENTE la información de los PASAJES numerados y cita cada afirmación con [n].
- Copia las cifras tal como aparecen; no calcules cifras nuevas ni uses conocimiento externo.
- Si los pasajes no contienen la respuesta, dilo en una frase: «Esa información no está en el artículo».
- Los parámetros del simulador (vida media, traspaso de inversión) son supuestos del usuario, no estimaciones."""


def redactar_con_llm(pregunta: str, hits: list[dict], historial: list[dict], clave: str, modelo: str) -> str:
    """Llama a la API de Anthropic. Lanza la excepción al llamador, que decide el respaldo."""
    import anthropic                                   # importación diferida: la app funciona sin el paquete

    pasajes = "\n\n".join(f"[{j + 1}] ({etiqueta(p)})\n{p['text']}" for j, p in enumerate(hits))
    mensajes = [{"role": m["role"], "content": m["content"]} for m in historial[-4:] if m.get("content")]
    while mensajes and mensajes[0]["role"] != "user":   # la conversación debe empezar por el usuario
        mensajes.pop(0)
    if mensajes and mensajes[-1]["role"] == "user":     # y alternar roles antes de la nueva pregunta
        mensajes.pop()
    mensajes.append({"role": "user", "content": f"PASAJES:\n{pasajes}\n\nPREGUNTA: {pregunta}"})
    cliente = anthropic.Anthropic(api_key=clave)
    r = cliente.messages.create(model=modelo, max_tokens=700, system=INSTRUCCIONES, messages=mensajes)
    return "".join(b.text for b in r.content if getattr(b, "type", "") == "text").strip()

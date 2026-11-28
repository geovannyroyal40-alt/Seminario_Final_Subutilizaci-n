"""Asistente investigativo (modelo RAG): recuperación sobre el artículo, sus datos y la documentación de la app, y respuesta
generada con un modelo de lenguaje a partir de los pasajes recuperados (o extractiva si no hay clave de API)."""
import json

import pandas as pd
import streamlit as st

from src import asistente, contenido, datos, estilos

TITULO = "Asistente investigativo (modelo RAG)"
SUGERENCIAS = ["¿Qué es la latencia y cuánto vale en Nariño?", "¿Por qué la brecha cambia de signo entre LU1 y LU4?",
               "Compara LU4 de Nariño y Colombia en 2024", "¿Cómo evolucionó LU4 en Nariño entre 2021 y 2025?",
               "¿Qué explica la descomposición de Oaxaca-Blinder?", "¿Cuáles son las limitaciones del estudio?",
               "¿Qué departamento tiene la mayor subutilización LU4?", "¿Cuál es el LU4 de las mujeres en Nariño?",
               "What are the hypotheses of the study?"]
IDIOMAS = {"auto": "Automático (según la pregunta)", "es": "Español", "en": "Inglés"}
TIPOS = {"texto": "artículo", "tabla": "tabla del artículo", "nota": "nota del artículo", "ecuación": "ecuación",
         "dato": "ficha de datos", "app": "nota de la app", "conocimiento": "conocimiento de la app", "metadatos": "artículo",
         "referencia": "referencia"}
DIAGRAMA = """digraph RAG {
  rankdir=LR; bgcolor="transparent"; node [shape=box, style="rounded,filled", fontname="Helvetica", fontsize=11, color="#e4dccb", fillcolor="#fbf8f1"];
  edge [color="#8a7f6c"];
  P [label="Pregunta\\n(español o inglés)", fillcolor="#12233d", fontcolor="#ece6d9", color="#12233d"];
  I [label="1. Interpretación\\nidioma · seguimiento\\naño · territorio · grupo · indicador"];
  C [label="Corpus indexado\\nartículo ES/EN y referencias\\nfichas de datos (CSV)\\nconocimiento de la app", shape=cylinder];
  R [label="2. Recuperación\\nBM25 + raíces Snowball\\nsinónimos bilingües"];
  O [label="3. Reordenamiento\\npor entidades y sección\\nfiltro de pertinencia"];
  G [label="4. Generación\\nmodelo de lenguaje\\ncon los pasajes citados [n]", fillcolor="#f6e3dc", color="#b5452c"];
  E [label="4'. Respuesta extractiva\\n(sin clave de API)"];
  A [label="Respuesta citada\\n+ pasajes de soporte", fillcolor="#12233d", fontcolor="#ece6d9", color="#12233d"];
  P -> I -> R -> O; C -> R; O -> G -> A; O -> E -> A;
}"""


@st.cache_resource(show_spinner=False)
def indice() -> asistente.Indice:
    return asistente.indice_completo(datos, contenido)


def _evaluacion() -> dict | None:
    try:
        with open(datos.DATOS / "auditoria" / "evaluacion_asistente_resultados.json", encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return None


def _modelo_rag(clave: str | None, modelo: str) -> None:
    """Explica el modelo RAG: arquitectura, corpus, parámetros y evaluación."""
    with st.expander("Cómo funciona el modelo RAG de este asistente", expanded=False):
        st.markdown(
            "El asistente es un modelo de **recuperación aumentada por generación (RAG)**: antes de responder, recupera los pasajes "
            "pertinentes del artículo, de sus tablas y de la documentación de la app; luego un modelo de lenguaje redacta la respuesta "
            "**solo con esos pasajes** y cita cada uno con [n]. Así la respuesta queda anclada a la investigación y se puede verificar.")
        st.graphviz_chart(DIAGRAMA)
        c1, c2 = st.columns([3, 2], gap="large")
        with c1:
            comp = pd.DataFrame(asistente.componentes_corpus(indice()))
            estilos.tabla(comp, "A.1", f"Corpus indexado: {int(comp['Total'].sum())} pasajes")
        with c2:
            st.markdown(
                "**Parámetros**\n\n"
                "- Recuperación: BM25 (k1 = 1,5; b = 0,75) con raíces Snowball por idioma.\n"
                "- Reordenamiento por año, territorio, grupo, indicador y sección del artículo.\n"
                "- Fichas de datos: valor exacto de cada tabla del artículo y del mapa departamental.\n"
                f"- Generación: `{modelo}` " + ("(activa)." if clave else "(inactiva: falta `ANTHROPIC_API_KEY` en *Secrets*).") + "\n"
                "- Sin clave, la respuesta es extractiva: cifras y frases textuales de los pasajes.")
        ev = _evaluacion()
        if ev:
            filas = [(n, ev["linea_base"].get(k, "—"), f"{ev[k]['aciertos']} de {ev[k]['n']}") for k, n in
                     (("ajuste", "Ajuste: conceptos, resultados, cifras, departamentos, inglés, seguimiento"),
                      ("control", "Control redactado aparte"), ("amplia", "Dudas abiertas: hipótesis, autores, comparaciones, tendencias"),
                      ("ciega", "Preguntas nuevas, evaluadas a ciegas")) if k in ev]
            estilos.tabla(pd.DataFrame(filas, columns=["Conjunto de preguntas", "Versión anterior", "Versión actual"]), "A.2",
                          "Exactitud de la recuperación en modo extractivo")
            if "ciega_primera" in ev:
                st.caption(f"En el conjunto de preguntas nuevas, la primera corrida a ciegas obtuvo {ev['ciega_primera']}; los errores que "
                           "reveló se corrigieron en el código. Recalcule con `python scripts/evaluar_asistente.py --guardar`.")


def render() -> None:
    estilos.titulo_pagina("Herramientas · Consulta", TITULO,
                          "Resuelva cualquier duda sobre la investigación: conceptos, resultados, cifras de un año, grupo o departamento, "
                          "comparaciones, tendencias, metodología, hipótesis, limitaciones, autores o el funcionamiento de la app, en español "
                          "o en inglés. El modelo RAG recupera los pasajes del artículo y de sus datos, redacta la respuesta con ellos y los "
                          "cita; admite preguntas de seguimiento como «¿y en Colombia?» o «¿y en 2024?».")
    try:
        secretos = st.secrets
    except Exception:
        secretos = None
    clave = asistente.clave_api(secretos)
    modelo = asistente.modelo_api(secretos)
    c1, c2, c3 = st.columns([2, 1, 1], gap="medium")
    c1.markdown(estilos.kpi("Modo de respuesta", "Generativa (RAG con LLM)" if clave else "Extractiva",
                            f"modelo {modelo}, solo con los pasajes recuperados" if clave else
                            "agregue ANTHROPIC_API_KEY en Secrets para activar la generación"), unsafe_allow_html=True)
    idioma = c2.selectbox("Idioma de los pasajes", list(IDIOMAS), format_func=IDIOMAS.get)
    k = c3.slider("Pasajes recuperados", 3, 12, 8 if clave else 6)
    _modelo_rag(clave, modelo)

    if "historial" not in st.session_state:
        st.session_state.historial = []
    st.markdown("**Preguntas sugeridas**")
    cols = st.columns(3)
    elegida = None
    for i, s in enumerate(SUGERENCIAS):
        if cols[i % 3].button(s, key=f"sug{i}", **estilos.ANCHO):
            elegida = s
    if st.session_state.historial and st.button("Nueva conversación"):
        st.session_state.historial = []
        st.rerun()

    for m in st.session_state.historial:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])
            if m.get("consulta"):
                st.caption(f"Consulta interpretada: {m['consulta']}")
            if m.get("fuentes"):
                with st.expander("Pasajes citados"):
                    st.markdown(m["fuentes"])

    pregunta = st.chat_input("Escriba su pregunta sobre la investigación") or elegida
    if not pregunta:
        return
    with st.chat_message("user"):
        st.markdown(pregunta)
    anteriores = [m.get("consulta_usada", m["content"]) for m in st.session_state.historial if m["role"] == "user"]
    r = asistente.consultar(indice(), pregunta, anteriores, k, idioma)
    hits = r["hits"]
    # Con generación activa, una duda del tema sin pasaje directo se responde con los pasajes más cercanos.
    usar = hits or (r["cercanos"] if (clave and r["en_tema"]) else [])
    aviso = "" if hits else asistente.AVISO_SIN_PASAJES
    fuentes = "\n\n".join(f"**[{j + 1}]** *{asistente.etiqueta(p)}* · {TIPOS.get(p.get('kind'), p.get('kind'))} — {p['text']}"
                          for j, p in enumerate(usar))
    consulta = f"{pregunta} · se interpreta junto con «{anteriores[-1]}»" if r["reformulada"] else ""
    with st.chat_message("assistant"):
        if consulta:
            st.caption(f"Consulta interpretada: {consulta}")
        texto = ""
        if clave and usar:
            try:
                texto = st.write_stream(asistente.redactar_con_llm_stream(
                    pregunta, usar, st.session_state.historial, clave, modelo, aviso))
                texto = texto if isinstance(texto, str) else "".join(map(str, texto))
            except Exception as e:
                estilos.nota(f"No se pudo usar el modelo de lenguaje ({type(e).__name__}); se entrega la respuesta extractiva.")
                texto = ""
        if not texto:
            if not hits:
                texto = ("Esa información no está en el artículo ni en las notas de la aplicación. Pruebe con otros términos "
                         "(por ejemplo, LU4, latencia, brecha, Oaxaca-Blinder, un año o un departamento).")
                if r["en_tema"] and not clave:
                    texto += (" La pregunta parece relacionada con el tema: con el modo generativo activado (clave de API en "
                              "*Secrets*), el asistente puede complementar con conocimiento general marcado como «Fuera del artículo».")
                usar, fuentes = [], ""
            else:
                texto = asistente.respuesta_extractiva(hits, r["q"], ent=r["ent"], idioma=r["idioma"]) or "Los pasajes recuperados se muestran abajo."
                texto = "*Respuesta extractiva (cifras y frases textuales de los pasajes citados):* " + texto
            st.markdown(texto)
        if usar:
            with st.expander("Pasajes citados"):
                st.markdown(fuentes)
    st.session_state.historial += [{"role": "user", "content": pregunta, "consulta_usada": r["consulta"]},
                                   {"role": "assistant", "content": texto, "fuentes": fuentes, "consulta": consulta}]

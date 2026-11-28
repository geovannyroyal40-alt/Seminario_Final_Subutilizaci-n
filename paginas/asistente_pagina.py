"""Asistente investigativo: recuperación de pasajes del artículo y fichas de datos, con respuesta citada."""
import json

import streamlit as st

from src import asistente, datos, estilos

SUGERENCIAS = ["¿Qué es la latencia y cuánto vale en Nariño?", "¿Por qué la brecha cambia de signo entre LU1 y LU4?",
               "¿Cuánto fue LU4 en Nariño en 2023?", "¿Qué explica la descomposición de Oaxaca-Blinder?",
               "¿Qué departamento tiene la mayor subutilización LU4?", "¿Cuál es el LU4 de las mujeres en Nariño?",
               "¿Cuáles son las limitaciones del estudio?", "¿Cómo funciona el simulador de econometría planeativa?",
               "What was LU4 in Nariño in 2025?"]
IDIOMAS = {"auto": "Automático (según la pregunta)", "es": "Español", "en": "Inglés"}
TIPOS = {"texto": "artículo", "tabla": "tabla del artículo", "nota": "nota del artículo", "ecuación": "ecuación",
         "dato": "ficha de datos", "app": "nota de la app", "metadatos": "artículo"}


@st.cache_resource(show_spinner=False)
def indice() -> asistente.Indice:
    fichas = asistente.construir_fichas(datos.indicadores(), datos.zona_sexo(), datos.disimilitud(), datos.oaxaca(),
                                        datos.validacion(), datos.departamental())
    return asistente.Indice(datos.corpus() + asistente.NOTAS_APP + fichas)


def _evaluacion() -> dict | None:
    try:
        with open(datos.DATOS / "auditoria" / "evaluacion_asistente_resultados.json", encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return None


def render() -> None:
    estilos.titulo_pagina("Herramientas · Consulta", "Asistente investigativo",
                          "Pregunte por resultados, conceptos, cifras de un año, grupo o departamento, metodología, roles del equipo o "
                          "la lógica del simulador, en español o en inglés. El asistente recupera los pasajes del artículo y las fichas "
                          "de datos pertinentes y responde citándolos; si algo no está en el artículo, lo dice. Admite preguntas de "
                          "seguimiento como «¿y en Colombia?» o «¿y en 2024?».")
    try:
        secretos = st.secrets
    except Exception:
        secretos = None
    clave = asistente.clave_api(secretos)
    c1, c2, c3 = st.columns([2, 1, 1], gap="medium")
    c1.markdown(estilos.kpi("Modo de respuesta", "Redactada con LLM" if clave else "Extractiva",
                            "con clave configurada en st.secrets" if clave else "sin clave de API: cifras y frases textuales del artículo"),
                unsafe_allow_html=True)
    idioma = c2.selectbox("Idioma de los pasajes", list(IDIOMAS), format_func=IDIOMAS.get)
    k = c3.slider("Pasajes recuperados", 3, 10, 6)

    ev = _evaluacion()
    if ev:
        with st.expander("¿Qué tan confiable es el asistente?"):
            st.markdown(
                f"En modo extractivo, el asistente responde correctamente **{ev['ajuste']['aciertos']} de {ev['ajuste']['n']}** preguntas "
                f"del conjunto de ajuste y **{ev['control']['aciertos']} de {ev['control']['n']}** preguntas de control redactadas aparte, "
                "que incluyen conceptos, resultados, cifras por año y grupo, departamentos, preguntas en inglés, preguntas de "
                "seguimiento y preguntas ajenas al artículo, que debe rechazar. La versión anterior, solo con BM25 sobre el texto, "
                f"respondía {ev['linea_base']['ajuste']} y {ev['linea_base']['control']}. Las preguntas y el resultado de cada una están en "
                "`data/auditoria/` y se recalculan con `python scripts/evaluar_asistente.py --guardar`.")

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

    pregunta = st.chat_input("Escriba su pregunta sobre el artículo") or elegida
    if not pregunta:
        return
    with st.chat_message("user"):
        st.markdown(pregunta)
    anteriores = [m.get("consulta_usada", m["content"]) for m in st.session_state.historial if m["role"] == "user"]
    r = asistente.consultar(indice(), pregunta, anteriores, k, idioma)
    hits = r["hits"]
    fuentes = "\n\n".join(f"**[{j + 1}]** *{asistente.etiqueta(p)}* · {TIPOS.get(p.get('kind'), p.get('kind'))} — {p['text']}"
                          for j, p in enumerate(hits))
    consulta = f"{pregunta} · se interpreta junto con «{anteriores[-1]}»" if r["reformulada"] else ""
    with st.chat_message("assistant"):
        if consulta:
            st.caption(f"Consulta interpretada: {consulta}")
        texto = ""
        if not hits:
            texto = ("Esa información no está en el artículo ni en las notas de la aplicación. Pruebe con otros términos "
                     "(por ejemplo, LU4, latencia, brecha, Oaxaca-Blinder, un año o un departamento).")
            st.markdown(texto)
        else:
            if clave:
                try:
                    texto = st.write_stream(asistente.redactar_con_llm_stream(
                        pregunta, hits, st.session_state.historial, clave, asistente.modelo_api(secretos)))
                    texto = texto if isinstance(texto, str) else "".join(texto)
                except Exception as e:
                    estilos.nota(f"No se pudo usar el LLM ({type(e).__name__}); se entrega la respuesta extractiva.")
                    texto = ""
            if not texto:
                texto = asistente.respuesta_extractiva(hits, r["q"], ent=r["ent"], idioma=r["idioma"]) or "Los pasajes recuperados se muestran abajo."
                texto = "*Respuesta extractiva (cifras y frases textuales de los pasajes citados):* " + texto
                st.markdown(texto)
            with st.expander("Pasajes citados"):
                st.markdown(fuentes)
    st.session_state.historial += [{"role": "user", "content": pregunta, "consulta_usada": r["consulta"]},
                                   {"role": "assistant", "content": texto, "fuentes": fuentes, "consulta": consulta}]

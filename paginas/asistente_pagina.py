"""Asistente investigativo: recuperación de pasajes del artículo y respuesta citada."""
import streamlit as st

from src import asistente, datos, estilos

SUGERENCIAS = ["¿Qué es la latencia y cuánto vale en Nariño?", "¿Por qué la brecha cambia de signo entre LU1 y LU4?",
               "¿Qué explica la descomposición de Oaxaca-Blinder?", "¿Cuáles son las limitaciones del estudio?",
               "¿Cómo funciona el simulador de econometría planeativa?", "¿Quiénes integran el equipo y qué rol tiene cada uno?"]


@st.cache_resource(show_spinner=False)
def indice() -> asistente.Indice:
    return asistente.Indice(datos.corpus() + asistente.NOTAS_APP)


def render() -> None:
    estilos.titulo_pagina("Herramientas · Consulta", "Asistente investigativo",
                          "Pregunte por resultados, conceptos, metodología, roles del equipo o la lógica del simulador. El asistente recupera los "
                          "pasajes pertinentes del artículo y responde citándolos; si algo no está en el artículo, lo dice.")
    try:
        secretos = st.secrets
    except Exception:
        secretos = None
    clave = asistente.clave_api(secretos)
    c1, c2, c3 = st.columns([2, 1, 1], gap="medium")
    c1.markdown(estilos.kpi("Modo de respuesta", "Redactada con LLM" if clave else "Extractiva",
                            "con clave configurada en st.secrets" if clave else "sin clave de API: frases textuales del artículo"),
                unsafe_allow_html=True)
    idioma = c2.selectbox("Idioma de los pasajes", ["es", "en"], format_func=lambda x: {"es": "Español", "en": "Inglés"}[x])
    k = c3.slider("Pasajes recuperados", 3, 10, 6)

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
            if m.get("fuentes"):
                with st.expander("Pasajes citados"):
                    st.markdown(m["fuentes"])

    pregunta = st.chat_input("Escriba su pregunta sobre el artículo") or elegida
    if not pregunta:
        return
    with st.chat_message("user"):
        st.markdown(pregunta)
    idx = indice()
    hits, q = idx.buscar(pregunta, k, idioma)
    if not hits:
        hits, q = idx.buscar(pregunta, k, None)
    if hits and not idx.pertinente(q, hits):
        hits = []
    fuentes = "\n\n".join(f"**[{j + 1}]** *{asistente.etiqueta(p)}* — {p['text'][:420]}{'…' if len(p['text']) > 420 else ''}"
                          for j, p in enumerate(hits))
    with st.chat_message("assistant"):
        if not hits:
            texto = ("Esa información no está en el artículo ni en las notas de la aplicación. Pruebe con otros términos "
                     "(por ejemplo, LU4, latencia, brecha, Oaxaca-Blinder).")
        else:
            texto = ""
            if clave:
                try:
                    with st.spinner("Redactando con los pasajes recuperados…"):
                        texto = asistente.redactar_con_llm(pregunta, hits, st.session_state.historial, clave, asistente.modelo_api(secretos))
                except Exception as e:
                    estilos.nota(f"No se pudo usar el LLM ({type(e).__name__}); se entrega la respuesta extractiva.")
            if not texto:
                texto = asistente.respuesta_extractiva(hits, q) or "Los pasajes recuperados se muestran abajo."
                texto = "*Respuesta extractiva (frases textuales de los pasajes citados):* " + texto
        st.markdown(texto)
        if hits:
            with st.expander("Pasajes citados"):
                st.markdown(fuentes)
    st.session_state.historial += [{"role": "user", "content": pregunta},
                                   {"role": "assistant", "content": texto, "fuentes": fuentes}]

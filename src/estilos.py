"""Sistema visual de la aplicación.

Concepto: «papel de archivo y tinta nocturna». Fondo arena cálido, tarjetas marfil con sombra suave,
barra lateral azul noche y acentos terracota (Nariño) frente a azul (Colombia). Títulos en serif
(Fraunces) y texto en sans (Inter), con Georgia/sistema como respaldo si las fuentes no cargan.
Los contrastes de color se verifican en `scripts/auditoria.py` (WCAG AA ≥ 4,5:1 para texto).
"""
from __future__ import annotations

import html
import re

import pandas as pd
import streamlit as st

# Paleta -----------------------------------------------------------------------------------------
NOCHE, NOCHE_2 = "#12233d", "#1d3557"
TERRACOTA, OCRE, SALVIA = "#b5452c", "#c98f1f", "#5e8b73"
ARENA, PAPEL, LINEA = "#f5f1e8", "#fffdf8", "#e4dccb"
TINTA, GRIS = "#1b2433", "#5b6472"
NARINO, COLOMBIA = TERRACOTA, NOCHE
COMPONENTES = {"Desocupados": NOCHE, "Subocupados por horas": OCRE, "Fuerza de trabajo potencial": SALVIA}
PARES_CONTRASTE = [("Texto sobre fondo", TINTA, ARENA), ("Texto sobre tarjeta", TINTA, PAPEL),
                   ("Texto secundario sobre tarjeta", GRIS, PAPEL), ("Acento terracota sobre tarjeta", TERRACOTA, PAPEL),
                   ("Texto claro sobre barra lateral", "#ece6d9", NOCHE), ("Texto blanco sobre portada", "#ffffff", NOCHE_2),
                   ("Texto del asistente sobre fondo blanco", "#111111", "#ffffff"), ("Marcador de la caja de chat", "#6b7280", "#ffffff")]


def _version() -> tuple:
    return tuple(int(x) for x in re.findall(r"\d+", st.__version__)[:2])


# Ancho completo compatible con versiones antiguas (use_container_width) y nuevas (width="stretch").
ANCHO = {"width": "stretch"} if _version() >= (1, 50) else {"use_container_width": True}

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,650&family=Inter:wght@400;500;600&display=swap');
:root {{
  --noche:{NOCHE}; --noche2:{NOCHE_2}; --terracota:{TERRACOTA}; --ocre:{OCRE}; --salvia:{SALVIA};
  --arena:{ARENA}; --papel:{PAPEL}; --linea:{LINEA}; --tinta:{TINTA}; --gris:{GRIS};
  --serif:'Fraunces', Georgia, 'Times New Roman', serif; --sans:'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif;
  --sombra:0 1px 2px rgba(18,35,61,.05), 0 10px 28px -14px rgba(18,35,61,.22);
}}
html, body, .stApp, [data-testid="stAppViewContainer"] {{ background: var(--arena); color: var(--tinta); font-family: var(--sans); }}
header[data-testid="stHeader"] {{ background: transparent; }}
.block-container, [data-testid="stMainBlockContainer"] {{ max-width: 1240px; padding-top: 1.6rem; padding-bottom: 3rem; }}
h1, h2, h3, h4, h5 {{ font-family: var(--serif) !important; color: var(--tinta); letter-spacing: -.012em; }}
p, li, label, .stMarkdown {{ font-family: var(--sans); }}

/* Barra lateral */
section[data-testid="stSidebar"] {{ background: linear-gradient(180deg, {NOCHE} 0%, #0d1a2f 100%); border-right: 0; }}
section[data-testid="stSidebar"] * {{ color: #ece6d9; }}
section[data-testid="stSidebar"] a[data-testid="stSidebarNavLink"] {{ border-radius: 10px; margin: 1px 0; height: auto; }}
section[data-testid="stSidebar"] a[data-testid="stSidebarNavLink"] * {{ white-space: normal !important; overflow: visible !important; text-overflow: clip !important; }}
section[data-testid="stSidebar"] a[data-testid="stSidebarNavLink"]:hover {{ background: rgba(255,255,255,.07); }}
section[data-testid="stSidebar"] [data-testid="stNavSectionHeader"] {{ color: #c9b98f !important; letter-spacing: .14em; font-size: .7rem; }}
.marca {{ padding: .3rem .2rem 1rem .2rem; border-bottom: 1px solid rgba(255,255,255,.12); margin-bottom: .8rem; }}
.marca .s {{ font-family: var(--serif); font-size: 1.15rem; line-height: 1.2; color: #fff; }}
.marca .t {{ font-size: .74rem; letter-spacing: .12em; text-transform: uppercase; color: #c9b98f; margin-top: .25rem; }}
.lateral-pie {{ font-size: .76rem; line-height: 1.45; color: #b9b2a2 !important; border-top: 1px solid rgba(255,255,255,.12); padding-top: .8rem; margin-top: 1rem; }}

/* Portada */
.hero {{ position: relative; overflow: hidden; border-radius: 22px; padding: 2.4rem 2.6rem 2.1rem 2.6rem; margin-bottom: 1.6rem;
        background: radial-gradient(120% 140% at 100% 0%, #2b4a74 0%, {NOCHE_2} 38%, {NOCHE} 100%); color: #fff; box-shadow: var(--sombra); }}
.hero:after {{ content: ""; position: absolute; right: -60px; bottom: -80px; width: 320px; height: 320px; border-radius: 50%;
              background: radial-gradient(circle, rgba(201,143,31,.35) 0%, rgba(201,143,31,0) 70%); }}
.hero .ceja {{ font-size: .76rem; letter-spacing: .18em; text-transform: uppercase; color: #e7cf9c; }}
.hero h1 {{ color: #fff !important; font-size: 2.55rem; line-height: 1.08; margin: .55rem 0 .5rem 0; max-width: 900px; font-weight: 650; }}
.hero .sub {{ font-family: var(--serif); font-style: italic; font-size: 1.15rem; color: #e9e4d8; max-width: 860px; }}
.chips {{ margin-top: 1.2rem; display: flex; flex-wrap: wrap; gap: .5rem; position: relative; z-index: 1; }}
.chip {{ font-size: .8rem; padding: .32rem .75rem; border-radius: 999px; background: rgba(255,255,255,.1); border: 1px solid rgba(255,255,255,.2); color: #fff; }}

/* Encabezados de sección */
.seccion {{ margin: 2.2rem 0 1rem 0; }}
.seccion .ceja {{ font-size: .74rem; letter-spacing: .16em; text-transform: uppercase; color: var(--terracota); font-weight: 600; }}
.seccion h2 {{ font-size: 1.75rem; margin: .2rem 0 .35rem 0; }}
.seccion .entrada {{ color: #3b4454; font-size: 1.02rem; line-height: 1.6; max-width: 900px; }}
.seccion hr {{ border: 0; height: 2px; width: 56px; background: var(--terracota); margin: .7rem 0 0 0; }}
.pagina-titulo {{ margin-bottom: 1.2rem; }}
.pagina-titulo .ceja {{ font-size: .76rem; letter-spacing: .18em; text-transform: uppercase; color: var(--terracota); font-weight: 600; }}
.pagina-titulo h1 {{ font-size: 2.3rem; margin: .25rem 0 .4rem 0; }}
.pagina-titulo .entrada {{ font-size: 1.06rem; color: #3b4454; max-width: 920px; line-height: 1.6; }}

/* Tarjetas */
.kpi {{ background: var(--papel); border: 1px solid var(--linea); border-radius: 16px; padding: 1.05rem 1.15rem 1rem 1.15rem;
       box-shadow: var(--sombra); height: 100%; }}
.kpi .et {{ font-size: .74rem; color: var(--gris); text-transform: uppercase; letter-spacing: .08em; font-weight: 600; }}
.kpi .v {{ font-family: var(--serif); font-size: 2.15rem; font-weight: 650; line-height: 1.1; margin: .35rem 0 .15rem 0; color: var(--tinta); }}
.kpi .v.ac {{ color: var(--terracota); }}
.kpi .d {{ font-size: .86rem; color: #3b4454; }}
.barras {{ margin-top: .6rem; }}
.barra {{ display: grid; grid-template-columns: 70px 1fr 48px; align-items: center; gap: .45rem; font-size: .78rem; color: var(--gris); margin-top: .22rem; }}
.barra .pista {{ background: #efe8da; border-radius: 99px; height: 8px; overflow: hidden; }}
.barra .rel {{ height: 8px; border-radius: 99px; }}
.barra .num {{ text-align: right; color: var(--tinta); font-weight: 600; }}
.tarjeta {{ background: var(--papel); border: 1px solid var(--linea); border-radius: 16px; padding: 1.1rem 1.25rem; box-shadow: var(--sombra);
           height: 100%; margin-bottom: .9rem; }}
.tarjeta .n {{ font-family: var(--serif); color: var(--terracota); font-size: 1.5rem; line-height: 1; }}
.tarjeta h4 {{ margin: .45rem 0 .4rem 0; font-size: 1.08rem; }}
.tarjeta p {{ margin: 0; font-size: .95rem; line-height: 1.58; color: #2d3544; }}
.tarjeta.oscura {{ background: linear-gradient(160deg, {NOCHE_2}, {NOCHE}); border: 0; }}
.tarjeta.oscura h4, .tarjeta.oscura p {{ color: #f1ece1 !important; }}
.tarjeta.oscura .n {{ color: #e7cf9c; }}
.persona {{ display: flex; gap: 1rem; align-items: flex-start; background: var(--papel); border: 1px solid var(--linea); border-radius: 16px;
           padding: 1.05rem 1.15rem; box-shadow: var(--sombra); height: 100%; }}
.avatar {{ flex: 0 0 52px; height: 52px; border-radius: 50%; display: flex; align-items: center; justify-content: center;
          font-family: var(--serif); font-size: 1.15rem; color: #fff; background: linear-gradient(135deg, {TERRACOTA}, {OCRE}); }}
.persona .n {{ font-family: var(--serif); font-size: 1.08rem; font-weight: 650; }}
.persona .r {{ color: var(--terracota); font-size: .9rem; font-weight: 600; margin: .15rem 0 .35rem 0; }}
.persona .x {{ color: #3b4454; font-size: .88rem; line-height: 1.5; }}
.persona a {{ color: var(--noche2); }}

/* Figuras, tablas y notas */
.fig {{ margin: 1.4rem 0 .45rem 0; }}
.fig .num {{ font-size: .74rem; letter-spacing: .14em; text-transform: uppercase; color: var(--terracota); font-weight: 600; }}
.fig .tit {{ font-family: var(--serif); font-size: 1.18rem; font-weight: 650; margin-top: .1rem; }}
.fig .sub {{ font-size: .9rem; color: var(--gris); margin-top: .1rem; }}
[data-testid="stPlotlyChart"] {{ background: var(--papel); border: 1px solid var(--linea); border-radius: 16px; padding: .6rem .7rem .3rem .7rem;
                                 box-shadow: var(--sombra); }}
[data-testid="stDataFrame"] {{ border-radius: 12px; overflow: hidden; box-shadow: var(--sombra); }}
.nota {{ font-size: .82rem; color: var(--gris); line-height: 1.5; margin: .5rem 0 1rem .2rem; }}
.nota b {{ color: #3b4454; }}
.lectura {{ background: var(--papel); border: 1px solid var(--linea); border-left: 4px solid var(--terracota); border-radius: 12px;
           padding: .9rem 1.1rem; font-size: .97rem; line-height: 1.62; margin: .7rem 0 1.2rem 0; box-shadow: var(--sombra); }}
.lectura .et {{ font-size: .72rem; letter-spacing: .14em; text-transform: uppercase; color: var(--terracota); font-weight: 700; display: block; margin-bottom: .2rem; }}
.aviso {{ background: #fbf3df; border: 1px solid #ecd9a8; border-radius: 12px; padding: .85rem 1.05rem; font-size: .93rem; line-height: 1.55; margin: .4rem 0 1rem 0; }}
.aviso b {{ color: #7a4f06; }}
table.apa {{ width: 100%; border-collapse: collapse; background: var(--papel); font-size: .9rem; font-variant-numeric: tabular-nums;
            border-radius: 14px; overflow: hidden; box-shadow: var(--sombra); }}
table.apa thead th {{ background: {NOCHE}; color: #f3eee3; font-weight: 600; padding: .6rem .7rem; text-align: center; font-size: .82rem; letter-spacing: .02em; }}
table.apa thead th:first-child {{ text-align: left; }}
table.apa td {{ padding: .5rem .7rem; border-bottom: 1px solid #eee6d6; text-align: center; color: var(--tinta); }}
table.apa td:first-child {{ text-align: left; }}
table.apa tbody tr:nth-child(even) td {{ background: #fbf8f1; }}
table.apa tr.destacada td {{ background: #f8e9e3 !important; font-weight: 600; }}
table.apa tr.grupo td {{ border-top: 2px solid #d9cfbb; }}
.tabla-titulo {{ margin: 1.4rem 0 .5rem 0; }}
.tabla-titulo .num {{ font-size: .74rem; letter-spacing: .14em; text-transform: uppercase; color: var(--noche2); font-weight: 700; }}
.tabla-titulo .tit {{ font-family: var(--serif); font-style: italic; font-size: 1.08rem; }}
.sintesis li {{ margin-bottom: .45rem; line-height: 1.55; }}
.pasos {{ counter-reset: paso; }}
.paso {{ display: flex; gap: .8rem; align-items: flex-start; margin-bottom: .65rem; }}
.paso .c {{ flex: 0 0 30px; height: 30px; border-radius: 50%; background: {NOCHE}; color: #fff; display: flex; align-items: center;
           justify-content: center; font-size: .85rem; font-weight: 600; }}
.paso .t {{ font-size: .95rem; line-height: 1.5; padding-top: .2rem; }}

/* Controles */
.stTabs [data-baseweb="tab-list"] {{ gap: .4rem; border-bottom: 1px solid var(--linea); }}
.stTabs [data-baseweb="tab"] {{ background: transparent; border-radius: 10px 10px 0 0; padding: .5rem 1rem; font-weight: 600; }}
.stTabs [aria-selected="true"] {{ background: var(--papel); }}
[data-testid="stExpander"] details {{ background: var(--papel); border: 1px solid var(--linea) !important; border-radius: 14px; }}
[data-testid="stChatMessage"] {{ background: #ffffff; border: 1px solid var(--linea); border-radius: 16px; box-shadow: var(--sombra); }}
[data-testid="stChatMessage"] p, [data-testid="stChatMessage"] li, [data-testid="stChatMessage"] span, [data-testid="stChatMessage"] em,
[data-testid="stChatMessage"] strong, [data-testid="stChatMessage"] div, [data-testid="stChatMessageContent"] * {{ color: #111111 !important; }}
[data-testid="stChatInput"], [data-testid="stChatInput"] > div {{ background: #ffffff !important; border-color: var(--linea) !important; }}
[data-testid="stChatInput"] textarea {{ color: #111111 !important; -webkit-text-fill-color: #111111 !important; background: #ffffff !important;
                                        caret-color: var(--terracota); }}
[data-testid="stChatInput"] textarea::placeholder {{ color: #6b7280 !important; -webkit-text-fill-color: #6b7280 !important; }}
[data-testid="stBottom"] > div, [data-testid="stBottomBlockContainer"] {{ background: var(--arena) !important; }}
.stButton button {{ border-radius: 999px; border: 1px solid var(--linea); background: var(--papel); }}
.stButton button:hover {{ border-color: var(--terracota); color: var(--terracota); }}
.stDownloadButton button {{ border-radius: 999px; }}
.pie {{ font-size: .8rem; color: var(--gris); border-top: 1px solid var(--linea); margin-top: 3rem; padding-top: .9rem; }}
</style>
"""


def aplicar() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def _e(t: str) -> str:
    return html.escape(str(t))


def hero(ceja: str, titulo: str, subtitulo: str, chips: list[str]) -> None:
    st.markdown(f'<div class="hero"><div class="ceja">{_e(ceja)}</div><h1>{_e(titulo)}</h1><div class="sub">{_e(subtitulo)}</div>'
                f'<div class="chips">{"".join(f"<span class=chip>{_e(c)}</span>" for c in chips)}</div></div>', unsafe_allow_html=True)


def titulo_pagina(ceja: str, titulo: str, entrada: str = "") -> None:
    st.markdown(f'<div class="pagina-titulo"><div class="ceja">{_e(ceja)}</div><h1>{_e(titulo)}</h1>'
                f'<div class="entrada">{entrada}</div></div>', unsafe_allow_html=True)


def seccion(ceja: str, titulo: str, entrada: str = "") -> None:
    st.markdown(f'<div class="seccion"><div class="ceja">{_e(ceja)}</div><h2>{_e(titulo)}</h2>'
                f'<div class="entrada">{entrada}</div><hr></div>', unsafe_allow_html=True)


def figura(numero: str, titulo: str, subtitulo: str = "") -> None:
    st.markdown(f'<div class="fig"><div class="num">Figura {numero}</div><div class="tit">{_e(titulo)}</div>'
                + (f'<div class="sub">{_e(subtitulo)}</div>' if subtitulo else "") + "</div>", unsafe_allow_html=True)


def nota(texto: str) -> None:
    st.markdown(f'<div class="nota">{texto}</div>', unsafe_allow_html=True)


def lectura(texto: str, etiqueta: str = "Lectura") -> None:
    st.markdown(f'<div class="lectura"><span class="et">{_e(etiqueta)}</span>{texto}</div>', unsafe_allow_html=True)


def aviso(texto: str) -> None:
    st.markdown(f'<div class="aviso">{texto}</div>', unsafe_allow_html=True)


def kpi(etiqueta: str, valor: str, detalle: str = "", acento: bool = False, barras: list[tuple] | None = None) -> str:
    """Tarjeta de indicador. `barras`: [(etiqueta, valor_numérico, texto, color)] para comparar territorios."""
    b = ""
    if barras:
        maximo = max(v for _, v, _, _ in barras) or 1
        b = '<div class="barras">' + "".join(
            f'<div class="barra"><span>{_e(et)}</span><div class="pista"><div class="rel" style="width:{100 * v / maximo:.1f}%;background:{c}"></div></div>'
            f'<span class="num">{_e(tx)}</span></div>' for et, v, tx, c in barras) + "</div>"
    return (f'<div class="kpi"><div class="et">{_e(etiqueta)}</div><div class="v{" ac" if acento else ""}">{_e(valor)}</div>'
            f'<div class="d">{detalle}</div>{b}</div>')


def fila_kpis(tarjetas: list[str]) -> None:
    for col, t in zip(st.columns(len(tarjetas)), tarjetas):
        col.markdown(t, unsafe_allow_html=True)


def tarjeta(titulo: str, texto: str, numero: str = "", oscura: bool = False) -> str:
    return (f'<div class="tarjeta{" oscura" if oscura else ""}">' + (f'<div class="n">{_e(numero)}</div>' if numero else "")
            + f"<h4>{_e(titulo)}</h4><p>{texto}</p></div>")


def persona(nombre: str, rol: str, detalle: str, orcid: str) -> str:
    iniciales = "".join(p[0] for p in nombre.split()[:1] + nombre.split()[2:3]).upper()
    return (f'<div class="persona"><div class="avatar">{_e(iniciales)}</div><div><div class="n">{_e(nombre)}</div>'
            f'<div class="r">{_e(rol)}</div><div class="x">{_e(detalle)}<br>ORCID '
            f'<a href="https://orcid.org/{_e(orcid)}" target="_blank">{_e(orcid)}</a></div></div></div>')


def pasos(items: list[str]) -> None:
    st.markdown('<div class="pasos">' + "".join(f'<div class="paso"><div class="c">{i}</div><div class="t">{t}</div></div>'
                                                for i, t in enumerate(items, 1)) + "</div>", unsafe_allow_html=True)


def tabla(df: pd.DataFrame, numero: str | None = None, titulo: str = "", formatos: dict | None = None,
          destacar: callable | None = None, grupo: str | None = None) -> None:
    """Tabla en estilo APA (encabezado oscuro, filas alternas). `formatos`: columna -> función de formato."""
    formatos = formatos or {}
    filas, anterior = [], None
    for _, r in df.iterrows():
        clases = []
        if destacar is not None and destacar(r):
            clases.append("destacada")
        if grupo and anterior is not None and r[grupo] != anterior:
            clases.append("grupo")
        repetido = grupo is not None and anterior is not None and r[grupo] == anterior
        anterior = r[grupo] if grupo else None
        celdas = "".join("<td></td>" if (repetido and c == grupo) else f"<td>{_e(formatos[c](r[c]) if c in formatos else r[c])}</td>"
                         for c in df.columns)
        filas.append(f'<tr class="{" ".join(clases)}">{celdas}</tr>')
    cab = "".join(f"<th>{_e(c)}</th>" for c in df.columns)
    tit = (f'<div class="tabla-titulo"><div class="num">Tabla {numero}</div><div class="tit">{_e(titulo)}</div></div>'
           if numero is not None else "")
    st.markdown(f'{tit}<table class="apa"><thead><tr>{cab}</tr></thead><tbody>{"".join(filas)}</tbody></table>', unsafe_allow_html=True)


def contraste(c1: str, c2: str) -> float:
    """Razón de contraste WCAG 2.1 entre dos colores hexadecimales."""
    def lum(h):
        rgb = [int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        rgb = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in rgb]
        return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]
    a, b = sorted([lum(c1), lum(c2)], reverse=True)
    return (a + 0.05) / (b + 0.05)

"""Gráficos Plotly con un estilo común (serif, fondo limpio, coma decimal)."""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from src.datos import fmt
from src.estilos import AZUL, COLOMBIA, COMPONENTES, GRIS, NARINO, ROJO

FUENTE = dict(family="Georgia, 'Times New Roman', serif", size=13, color="#1d2433")


def _estilo(fig: go.Figure, alto: int = 420, ytitulo: str = "", xtitulo: str = "") -> go.Figure:
    fig.update_layout(height=alto, font=FUENTE, plot_bgcolor="white", paper_bgcolor="rgba(0,0,0,0)",
                      margin=dict(l=10, r=10, t=30, b=10), separators=",.", hoverlabel=dict(font_family=FUENTE["family"]),
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title=None))
    fig.update_xaxes(showline=True, linecolor="#9ca3af", ticks="outside", title=xtitulo)
    fig.update_yaxes(gridcolor="#ececec", zeroline=False, title=ytitulo)
    return fig


def series(ind: pd.DataFrame, col: str, titulo: str) -> go.Figure:
    fig = go.Figure()
    for ter, color, simbolo in (("Nariño", NARINO, "circle"), ("Colombia", COLOMBIA, "square")):
        d = ind[ind["territorio"] == ter].sort_values("anio")
        fig.add_trace(go.Scatter(x=d["anio"], y=d[col], name=ter, mode="lines+markers+text", line=dict(color=color, width=2.6),
                                 marker=dict(symbol=simbolo, size=9, color="white", line=dict(color=color, width=2)),
                                 text=[fmt(v, 1) if a == d["anio"].max() else "" for a, v in zip(d["anio"], d[col])],
                                 textposition="middle right", textfont=dict(color=color),
                                 hovertemplate=f"{ter} %{{x}}: %{{y:.2f}} %<extra></extra>"))
    fig.add_vrect(x0=2020.6, x1=2021.4, fillcolor="#f3f4f6", line_width=0, layer="below",
                  annotation_text="marco anterior", annotation_position="top left", annotation_font_size=11, annotation_font_color=GRIS)
    fig.update_xaxes(dtick=1, range=[2020.6, 2025.6])
    return _estilo(fig, ytitulo=titulo)


def brechas(ind: pd.DataFrame) -> go.Figure:
    n = ind[ind["territorio"] == "Nariño"].set_index("anio")
    c = ind[ind["territorio"] == "Colombia"].set_index("anio")
    fig = go.Figure()
    for col, color in zip(["LU1", "LU2", "LU3", "LU4"], ["#9ecae1", "#4f86b8", "#2e5c8a", "#132f4c"]):
        g = (n[col] - c[col]).round(2)
        fig.add_trace(go.Bar(x=g.index, y=g.values, name=col, marker_color=color,
                             hovertemplate=f"{col} %{{x}}: %{{y:+.2f}} pp<extra></extra>"))
    fig.add_hline(y=0, line_color="#374151", line_width=1)
    fig.update_xaxes(dtick=1)
    return _estilo(fig, ytitulo="Nariño − Colombia (puntos porcentuales)")


def sensibilidad(ind: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    d = ind.dropna(subset=["LU4_estricta"])
    for ter, color, dx in (("Nariño", NARINO, -0.08), ("Colombia", COLOMBIA, 0.08)):
        x = d[d["territorio"] == ter]
        for _, r in x.iterrows():
            fig.add_trace(go.Scatter(x=[r["anio"] + dx] * 2, y=[r["LU4_estricta"], r["LU4"]], mode="lines",
                                     line=dict(color=color, width=7), opacity=0.28, showlegend=False, hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=x["anio"] + dx, y=x["LU4"], name=f"{ter} · cota amplia", mode="markers+lines",
                                 line=dict(color=color, width=2), marker=dict(size=9, color="white", line=dict(color=color, width=2)),
                                 hovertemplate=f"{ter} %{{x:.0f}} amplia: %{{y:.2f}} %<extra></extra>"))
        fig.add_trace(go.Scatter(x=x["anio"] + dx, y=x["LU4_estricta"], name=f"{ter} · cota estricta", mode="markers+lines",
                                 line=dict(color=color, width=1.6, dash="dash"), marker=dict(size=8, color=color),
                                 hovertemplate=f"{ter} %{{x:.0f}} estricta: %{{y:.2f}} %<extra></extra>"))
    fig.update_xaxes(tickvals=[2022, 2023, 2024, 2025])
    return _estilo(fig, ytitulo="LU4 (%)")


def composicion(ind: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    d = ind.sort_values(["anio", "territorio"], ascending=[True, False])
    x = [d["anio"].astype(str), d["territorio"]]
    for col, nombre in (("pct_D", "Desocupados"), ("pct_SIH", "Subocupados por horas"), ("pct_FTP", "Fuerza de trabajo potencial")):
        fig.add_trace(go.Bar(x=x, y=d[col], name=nombre, marker_color=COMPONENTES[nombre],
                             text=[f"{v:.0f}" for v in d[col]], textposition="inside", insidetextfont=dict(color="white"),
                             hovertemplate=nombre + ": %{y:.1f} %<extra></extra>"))
    fig.update_layout(barmode="stack")
    return _estilo(fig, alto=440, ytitulo="% de la población subutilizada")


def zona_sexo(zs: pd.DataFrame, col: str) -> go.Figure:
    fig = go.Figure()
    for ter, color in (("Nariño", NARINO), ("Colombia", COLOMBIA)):
        d = zs[zs["territorio"] == ter]
        fig.add_trace(go.Bar(x=d["categoria"], y=d[col], name=ter, marker_color=color, text=[fmt(v, 1) for v in d[col]],
                             textposition="outside", hovertemplate=f"{ter} · %{{x}}: %{{y:.1f}} %<extra></extra>"))
    fig.update_layout(barmode="group", bargap=0.25)
    return _estilo(fig, ytitulo=f"{col} (%)")


def disimilitud(dis: pd.DataFrame) -> go.Figure:
    d = dis[dis["poblacion"] != "Subutilizados (total)"]
    orden = ["Sexo", "Edad", "Escolaridad", "Posición ocupacional", "Informalidad (pensión)", "Rama de actividad"]
    fig = go.Figure()
    for pob, color in (("Ocupados", "#9fb3c8"), ("Subocupados por horas", ROJO)):
        x = d[d["poblacion"] == pob].set_index("variable").reindex(orden)
        fig.add_trace(go.Bar(y=orden, x=x["D"], name=pob, orientation="h", marker_color=color,
                             text=[fmt(v, 2) + (" *" if f else "") for v, f in zip(x["D"], x["indicativo_celdas_pequenas"])],
                             textposition="outside", hovertemplate=pob + " · %{y}: D = %{x:.2f}<extra></extra>"))
    fig.update_layout(barmode="group", bargap=0.3)
    fig.update_xaxes(range=[0, 0.36])
    return _estilo(fig, alto=430, xtitulo="Índice de disimilitud D, Nariño − Colombia (2021–2025)")


def oaxaca_detalle(contrib: pd.DataFrame) -> go.Figure:
    d = contrib.sort_values("contribucion_pp")
    fig = go.Figure(go.Bar(
        y=d["variable"], x=d["contribucion_pp"], orientation="h",
        marker_color=[ROJO if v > 0 else AZUL for v in d["contribucion_pp"]],
        error_x=dict(type="data", array=1.96 * d["ee_pp"], color="#4b5563", thickness=1.2, width=4),
        text=[fmt(v, 2) for v in d["contribucion_pp"]], textposition="outside",
        hovertemplate="%{y}: %{x:.2f} pp<extra></extra>"))
    fig.add_vline(x=0, line_color="#374151", line_width=1)
    return _estilo(fig, alto=380, xtitulo="Contribución al componente explicado (pp) · barras: IC 95 % bootstrap")


def particion(ob: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    etiquetas = {"A": "Modelo A<br>subutilización", "B": "Modelo B<br>subocupación"}
    for comp, nombre, color in (("explicado", "Explicado por composición", AZUL), ("no_explicado", "No explicado", "#c9a35a")):
        xs, ys, txt = [], [], []
        for m in ("A", "B"):
            t = ob[(ob["modelo"] == m) & (ob["especificacion"] == "logit")].set_index("componente")["valor_pp"]
            xs.append(etiquetas[m]); ys.append(t[comp]); txt.append(f"{fmt(t[comp], 2)} pp ({fmt(100 * t[comp] / t['diferencia'], 1)} %)")
        fig.add_trace(go.Bar(x=xs, y=ys, name=nombre, marker_color=color, text=txt, textposition="inside",
                             insidetextfont=dict(color="white"), hovertemplate="%{x}: %{y:.2f} pp<extra></extra>"))
    fig.update_layout(barmode="stack")
    return _estilo(fig, alto=400, ytitulo="Brecha Nariño − resto del país (pp)")


def trayectoria(tr: pd.DataFrame, delta: float, inf: float, sup: float) -> go.Figure:
    fig = go.Figure()
    escala = tr["respuesta_pp"] / delta if delta else tr["respuesta_pp"] * 0
    fig.add_trace(go.Scatter(x=list(tr["periodo"]) + list(tr["periodo"])[::-1],
                             y=list(escala * sup) + list(escala * inf)[::-1], fill="toself", fillcolor="rgba(162,59,42,0.12)",
                             line=dict(width=0), name="Banda 95 % (incertidumbre del artículo)", hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=tr["periodo"], y=tr["respuesta_pp"], mode="lines+markers", name="Respuesta (pp)",
                             line=dict(color=ROJO, width=2.6), marker=dict(size=7),
                             hovertemplate="Periodo %{x}: %{y:.3f} pp<extra></extra>"))
    fig.add_hline(y=0, line_color="#374151", line_width=1)
    return _estilo(fig, alto=380, ytitulo="Cambio en la probabilidad de Nariño (pp)", xtitulo="Años desde el inicio de la política")

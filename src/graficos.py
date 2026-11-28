"""Gráficos Plotly con el sistema visual de la app: fondo marfil, Inter, rejilla tenue y coma decimal."""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from src.datos import fmt
from src.estilos import COLOMBIA, COMPONENTES, GRIS, LINEA, NARINO, NOCHE, NOCHE_2, OCRE, PAPEL, SALVIA, TERRACOTA, TINTA

FUENTE = dict(family="Inter, system-ui, 'Segoe UI', sans-serif", size=13, color=TINTA)
AZULES = ["#a9c4de", "#5f8fbf", "#2f5f8f", NOCHE]


def _estilo(fig: go.Figure, alto: int = 400, ytitulo: str = "", xtitulo: str = "", leyenda: bool = True) -> go.Figure:
    fig.update_layout(
        height=alto, font=FUENTE, plot_bgcolor=PAPEL, paper_bgcolor=PAPEL, separators=",.",
        margin=dict(l=8, r=16, t=40 if leyenda else 14, b=8), showlegend=leyenda,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title=None, font=dict(size=12)),
        hoverlabel=dict(bgcolor="white", bordercolor=LINEA, font=dict(family=FUENTE["family"], color=TINTA)),
        bargap=0.28)
    fig.update_xaxes(showline=True, linecolor="#cfc5b1", ticks="outside", tickcolor="#cfc5b1", title=xtitulo,
                     title_font=dict(size=12, color=GRIS), gridcolor="rgba(0,0,0,0)")
    fig.update_yaxes(gridcolor="#ece5d6", zeroline=False, title=ytitulo, title_font=dict(size=12, color=GRIS), ticks="")
    return fig


def serie(ind: pd.DataFrame, col: str, titulo: str, alto: int = 300) -> go.Figure:
    fig = go.Figure()
    fig.add_vrect(x0=2020.55, x1=2021.45, fillcolor="#efe8da", line_width=0, layer="below")
    for ter, color, simbolo in (("Colombia", COLOMBIA, "square"), ("Nariño", NARINO, "circle")):
        d = ind[ind["territorio"] == ter].sort_values("anio")
        ult = d["anio"].max()
        fig.add_trace(go.Scatter(
            x=d["anio"], y=d[col], name=ter, mode="lines+markers+text", line=dict(color=color, width=2.8, shape="spline", smoothing=0.4),
            marker=dict(symbol=simbolo, size=9, color=PAPEL, line=dict(color=color, width=2.4)),
            text=[fmt(v, 1) if a == ult else "" for a, v in zip(d["anio"], d[col])], textposition="middle right",
            textfont=dict(color=color, size=12, family=FUENTE["family"]), cliponaxis=False,
            hovertemplate=f"<b>{ter}</b> · %{{x}}<br>{col}: %{{y:.2f}} %<extra></extra>"))
    fig.update_layout(title=dict(text=f"<b>{titulo}</b>", x=0.01, y=0.97, font=dict(size=13.5, color=TINTA)))
    fig.update_xaxes(dtick=1, range=[2020.5, 2025.75])
    fig = _estilo(fig, alto=alto, ytitulo="%", leyenda=False)
    fig.update_layout(margin=dict(l=8, r=16, t=42, b=8))
    return fig


def brechas(tabla: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    for col, color in zip(["LU1", "LU2", "LU3", "LU4"], AZULES):
        fig.add_trace(go.Bar(x=tabla["anio"], y=tabla[col], name=col, marker=dict(color=color, line=dict(width=0)),
                             hovertemplate=f"{col} · %{{x}}: %{{y:+.2f}} pp<extra></extra>"))
    fig.add_hline(y=0, line_color=TINTA, line_width=1.2)
    fig.add_annotation(x=2025.45, y=0.4, text="Nariño por encima", showarrow=False, xanchor="right", yanchor="bottom", font=dict(size=11, color=GRIS))
    fig.add_annotation(x=2025.45, y=-0.4, text="Nariño por debajo", showarrow=False, xanchor="right", yanchor="top", font=dict(size=11, color=GRIS))
    fig.update_xaxes(dtick=1)
    return _estilo(fig, alto=410, ytitulo="Nariño − Colombia (puntos porcentuales)")


def sensibilidad(ind: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    d = ind.dropna(subset=["LU4_estricta"])
    for ter, color, dx in (("Nariño", NARINO, -0.09), ("Colombia", COLOMBIA, 0.09)):
        x = d[d["territorio"] == ter]
        for _, r in x.iterrows():
            fig.add_trace(go.Scatter(x=[r["anio"] + dx] * 2, y=[r["LU4_estricta"], r["LU4"]], mode="lines",
                                     line=dict(color=color, width=9), opacity=0.22, showlegend=False, hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=x["anio"] + dx, y=x["LU4"], name=f"{ter} · cota amplia", mode="markers",
                                 marker=dict(size=12, color=PAPEL, line=dict(color=color, width=2.6)),
                                 hovertemplate=f"{ter} %{{x:.0f}} · amplia: %{{y:.2f}} %<extra></extra>"))
        fig.add_trace(go.Scatter(x=x["anio"] + dx, y=x["LU4_estricta"], name=f"{ter} · cota estricta", mode="markers",
                                 marker=dict(size=11, color=color),
                                 hovertemplate=f"{ter} %{{x:.0f}} · estricta: %{{y:.2f}} %<extra></extra>"))
    fig.update_xaxes(tickvals=[2022, 2023, 2024, 2025], range=[2021.6, 2025.4])
    return _estilo(fig, alto=420, ytitulo="LU4 (%)")


def composicion(ind: pd.DataFrame) -> go.Figure:
    d = ind.sort_values(["anio", "territorio"], ascending=[True, False])
    x = [d["anio"].astype(str), d["territorio"]]
    fig = go.Figure()
    for col, nombre in (("pct_D", "Desocupados"), ("pct_SIH", "Subocupados por horas"), ("pct_FTP", "Fuerza de trabajo potencial")):
        fig.add_trace(go.Bar(x=x, y=d[col], name=nombre, marker=dict(color=COMPONENTES[nombre], line=dict(color=PAPEL, width=1.2)),
                             text=[f"{v:.0f}" for v in d[col]], textposition="inside", insidetextanchor="middle",
                             textfont=dict(color="white", size=12), hovertemplate=nombre + ": %{y:.1f} %<extra></extra>"))
    fig.update_layout(barmode="stack", bargap=0.18)
    fig.update_yaxes(range=[0, 100])
    return _estilo(fig, alto=440, ytitulo="% de la población subutilizada")


def zona_sexo(zs: pd.DataFrame, col: str) -> go.Figure:
    fig = go.Figure()
    for ter, color in (("Nariño", NARINO), ("Colombia", COLOMBIA)):
        d = zs[zs["territorio"] == ter]
        fig.add_trace(go.Bar(x=d["categoria"], y=d[col], name=ter, marker=dict(color=color),
                             text=[fmt(v, 1) for v in d[col]], textposition="outside", textfont=dict(size=12),
                             cliponaxis=False, hovertemplate=f"{ter} · %{{x}}: %{{y:.1f}} %<extra></extra>"))
    fig.update_layout(barmode="group", bargap=0.3, bargroupgap=0.06)
    fig.update_yaxes(range=[0, max(zs[col]) * 1.18])
    return _estilo(fig, alto=410, ytitulo=f"{col} (%)")


def disimilitud(dis: pd.DataFrame) -> go.Figure:
    d = dis[dis["poblacion"] != "Subutilizados (total)"]
    orden = ["Sexo", "Edad", "Escolaridad", "Posición ocupacional", "Informalidad (pensión)", "Rama de actividad"]
    fig = go.Figure()
    fig.add_hrect(y0=2.5, y1=5.6, fillcolor="#f6ece4", line_width=0, layer="below")
    fig.add_annotation(x=0.352, y=5.45, text="Estructura laboral", showarrow=False, xanchor="right", font=dict(size=11, color=TERRACOTA))
    fig.add_annotation(x=0.352, y=2.35, text="Estructura sociodemográfica", showarrow=False, xanchor="right", yanchor="top", font=dict(size=11, color=GRIS))
    for pob, color in (("Ocupados", "#93abc7"), ("Subocupados por horas", TERRACOTA)):
        x = d[d["poblacion"] == pob].set_index("variable").reindex(orden)
        fig.add_trace(go.Bar(y=orden, x=x["D"], name=pob, orientation="h", marker=dict(color=color),
                             text=[fmt(v, 2) + (" *" if f else "") for v, f in zip(x["D"], x["indicativo_celdas_pequenas"])],
                             textposition="outside", cliponaxis=False, hovertemplate=pob + " · %{y}: D = %{x:.2f}<extra></extra>"))
    fig.update_layout(barmode="group", bargap=0.32)
    fig.update_xaxes(range=[0, 0.36], tickformat=".2f")
    return _estilo(fig, alto=460, xtitulo="Índice de disimilitud D (0 = distribuciones idénticas)")


def particion(ob: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    etiquetas = {"A": "Modelo A · subutilización", "B": "Modelo B · subocupación por horas"}
    for comp, nombre, color in (("explicado", "Explicado por composición", NOCHE_2), ("no_explicado", "No explicado", OCRE)):
        ys, xs, txt = [], [], []
        for m in ("B", "A"):
            t = ob[(ob["modelo"] == m) & (ob["especificacion"] == "logit")].set_index("componente")["valor_pp"]
            ys.append(etiquetas[m]); xs.append(t[comp])
            txt.append(f"{fmt(t[comp], 2)} pp · {fmt(100 * t[comp] / t['diferencia'], 1)} %")
        fig.add_trace(go.Bar(y=ys, x=xs, name=nombre, orientation="h", marker=dict(color=color), text=txt, textposition="inside",
                             insidetextanchor="middle", textfont=dict(color="white", size=12.5), hovertemplate="%{y}: %{x:.2f} pp<extra></extra>"))
    fig.update_layout(barmode="stack", bargap=0.42)
    return _estilo(fig, alto=290, xtitulo="Brecha Nariño − resto del país (puntos porcentuales)")


def oaxaca_detalle(contrib: pd.DataFrame) -> go.Figure:
    d = contrib.sort_values("contribucion_pp")
    fig = go.Figure(go.Bar(
        y=d["variable"], x=d["contribucion_pp"], orientation="h",
        marker=dict(color=[TERRACOTA if v > 0 else "#5f8fbf" for v in d["contribucion_pp"]]),
        error_x=dict(type="data", array=1.96 * d["ee_pp"], color="#4b5563", thickness=1.3, width=5),
        text=[fmt(v, 2) for v in d["contribucion_pp"]], textposition="outside", cliponaxis=False,
        hovertemplate="%{y}: %{x:.2f} pp<extra></extra>"))
    fig.add_vline(x=0, line_color=TINTA, line_width=1.1)
    return _estilo(fig, alto=380, xtitulo="Contribución al componente explicado (pp) · línea: IC 95 % bootstrap", leyenda=False)


def robustez(ob: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    for esp, nombre, color in (("logit", "Logit (principal)", NOCHE_2), ("MLP", "Modelo lineal de probabilidad", SALVIA)):
        xs, ys = [], []
        for m, et in (("A", "Modelo A"), ("B", "Modelo B")):
            t = ob[(ob["modelo"] == m) & (ob["especificacion"] == esp)].set_index("componente")["valor_pp"]
            xs.append(et); ys.append(100 * t["explicado"] / t["diferencia"])
        fig.add_trace(go.Bar(x=xs, y=ys, name=nombre, marker=dict(color=color), text=[fmt(v, 1, " %") for v in ys],
                             textposition="outside", cliponaxis=False, hovertemplate="%{x}: %{y:.1f} %<extra></extra>"))
    fig.update_layout(barmode="group")
    fig.update_yaxes(range=[0, 50])
    return _estilo(fig, alto=330, ytitulo="% de la brecha explicado")


def ranking(df: pd.DataFrame, col: str, nacional: float | None, etiqueta: str) -> go.Figure:
    d = df.sort_values(col)
    colores = [TERRACOTA if c == "52" else "#a9b8cc" for c in d["cod_dane"]]
    fig = go.Figure(go.Bar(y=d["departamento"], x=d[col], orientation="h", marker=dict(color=colores),
                           text=[fmt(v, 1) for v in d[col]], textposition="outside", cliponaxis=False,
                           hovertemplate="%{y}: %{x:.2f} %<extra></extra>"))
    if nacional is not None and nacional == nacional:
        fig.add_vline(x=nacional, line_color=NOCHE, line_dash="dot", line_width=1.4,
                      annotation_text=f"Total nacional {fmt(nacional, 1)}", annotation_position="top",
                      annotation_font=dict(size=11, color=NOCHE))
    fig.update_xaxes(range=[0, max(d[col]) * 1.16])
    fig = _estilo(fig, alto=max(420, 22 * len(d) + 80), xtitulo=etiqueta, leyenda=False)
    fig.update_yaxes(tickfont=dict(size=11.5), gridcolor="rgba(0,0,0,0)")
    return fig


def elasticidades(el: pd.DataFrame) -> go.Figure:
    d = el.sort_values("efecto_cierre_total_pp")
    fig = go.Figure(go.Bar(y=d["variable"], x=d["efecto_cierre_total_pp"], orientation="h",
                           marker=dict(color=[SALVIA if v < 0 else TERRACOTA for v in d["efecto_cierre_total_pp"]]),
                           text=[fmt(v, 2) for v in d["efecto_cierre_total_pp"]], textposition="outside", cliponaxis=False,
                           hovertemplate="%{y}: %{x:.2f} pp<extra></extra>"))
    fig.add_vline(x=0, line_color=TINTA, line_width=1.1)
    return _estilo(fig, alto=330, xtitulo="Cambio en la probabilidad de Nariño si se cierra el 100 % de la brecha (pp)", leyenda=False)


def trayectoria(tr: pd.DataFrame, delta: float, inf: float, sup: float) -> go.Figure:
    fig = go.Figure()
    escala = tr["respuesta_pp"] / delta if delta else tr["respuesta_pp"] * 0
    fig.add_trace(go.Scatter(x=list(tr["periodo"]) + list(tr["periodo"])[::-1], y=list(escala * sup) + list(escala * inf)[::-1],
                             fill="toself", fillcolor="rgba(181,69,44,0.13)", line=dict(width=0),
                             name="Banda 95 % (incertidumbre de las estimaciones del artículo)", hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=tr["periodo"], y=tr["respuesta_pp"], mode="lines+markers", name="Respuesta de la probabilidad (pp)",
                             line=dict(color=TERRACOTA, width=3), marker=dict(size=8, color=PAPEL, line=dict(color=TERRACOTA, width=2)),
                             hovertemplate="Año %{x}: %{y:.3f} pp<extra></extra>"))
    if delta:
        fig.add_hline(y=delta, line_color=GRIS, line_dash="dot", line_width=1,
                      annotation_text=f"Efecto de largo plazo {fmt(delta, 2)} pp", annotation_position="bottom right",
                      annotation_font=dict(size=11, color=GRIS))
    fig.add_hline(y=0, line_color=TINTA, line_width=1)
    fig.update_xaxes(dtick=1)
    return _estilo(fig, alto=380, ytitulo="Cambio en la probabilidad (pp)", xtitulo="Años desde el inicio de la política")


def matriz_calor(df: pd.DataFrame, columnas: dict, percentiles: pd.DataFrame, marca_no_rep: set) -> go.Figure:
    """Departamentos (filas) × indicadores (columnas). Color: posición relativa (0 = menor, 1 = mayor) en cada indicador;
    texto: valor del indicador. Nariño se resalta con un marco."""
    filas = [f"<b>{n}</b>" if c == "52" else (f"{n} †" if c in marca_no_rep else n) for c, n in zip(df["cod_dane"], df["departamento"])]
    z = percentiles[list(columnas)].values
    texto = [[fmt(v, 1) for v in fila] for fila in df[list(columnas)].values]
    escala = [[0, "#f3ede1"], [0.5, "#e3a983"], [1, "#8f2f1c"]]
    fig = go.Figure(go.Heatmap(z=z, x=list(columnas.values()), y=filas, text=texto, texttemplate="%{text}", textfont=dict(size=11),
                               colorscale=escala, zmin=0, zmax=1, xgap=2, ygap=2, customdata=texto,
                               colorbar=dict(title=dict(text="Posición relativa", side="right", font=dict(size=12)), thickness=12, len=0.6,
                                             tickvals=[0, 0.5, 1], ticktext=["Menor", "Media", "Mayor"], outlinewidth=0),
                               hovertemplate="%{y} · %{x}: %{customdata} %<extra></extra>"))
    if "52" in set(df["cod_dane"]):
        i = list(df["cod_dane"]).index("52")
        fig.add_shape(type="rect", xref="paper", x0=0, x1=1, y0=i - 0.5, y1=i + 0.5, line=dict(color=NOCHE, width=2.4))
    fig.update_yaxes(autorange="reversed", tickfont=dict(size=11.5), gridcolor="rgba(0,0,0,0)", ticks="")
    fig.update_xaxes(side="top", showline=False, ticks="", tickfont=dict(size=12))
    fig = _estilo(fig, alto=max(460, 24 * len(df) + 90), leyenda=False)
    fig.update_layout(margin=dict(l=8, r=8, t=36, b=8))
    return fig

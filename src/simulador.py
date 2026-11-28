"""Econometría planeativa: escenarios a partir de la descomposición de Oaxaca-Blinder del artículo.

Qué es y qué no es
------------------
No se reestima ningún modelo. El punto de partida son los componentes explicados por variable de la
Tabla 7 del artículo (logit; ponderaciones de Yun, 2004; normalización de Yun, 2005; 2022–2025):

    E_k = contribución de la variable k a la brecha Nariño − resto del país (puntos porcentuales).

E_k mide cuánto de la brecha se debe a que Nariño tiene una composición distinta en k. Si una política
cerrara una fracción s_k ∈ [0, 1] de esa diferencia de composición, la aproximación lineal de primer orden
—la misma que sustenta las ponderaciones de Yun— da el cambio de largo plazo en la probabilidad de Nariño:

    ΔP_LP = − Σ_k s_k · E_k.

Normalización y contención: s_k está acotada en [0, 1], de modo que |ΔP_LP| nunca supera el componente
explicado del modelo (Σ|E_k|); las respuestas se expresan en puntos porcentuales y como proporción de la
probabilidad inicial. La elasticidad de cierre ε_k = −E_k / P_N es el cambio proporcional de la
probabilidad de Nariño ante el cierre total de la brecha de composición en k.

La trayectoria tipo impulso-respuesta reparte ese efecto en el tiempo con un ajuste geométrico cuya
velocidad (vida media) es un **supuesto del usuario**: el artículo no estima dinámica. El canal de
inversión es también un **supuesto ilustrativo**: traduce un aumento porcentual de la inversión en una
fracción de cierre de la brecha de informalidad mediante un coeficiente de traspaso elegido por el
usuario. Ninguno de los dos parámetros es una estimación del artículo.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

VARIABLES = {
    "A": ["SEXO", "EDAD_GRUPO", "ESCOLARIDAD", "ZONA", "ANIO"],
    "B": ["SEXO", "EDAD_GRUPO", "ESCOLARIDAD", "ZONA", "ANIO", "RAMA", "POSICION", "INFORMAL"],
}
ETIQUETAS = {"SEXO": "Sexo", "EDAD_GRUPO": "Edad", "ESCOLARIDAD": "Escolaridad", "ZONA": "Zona",
             "ANIO": "Año (efectos fijos)", "RAMA": "Rama de actividad", "POSICION": "Posición ocupacional",
             "INFORMAL": "Informalidad (no cotiza a pensión)"}
MODELOS = {"A": "Modelo A · Probabilidad de estar subutilizado (fuerza de trabajo ampliada)",
           "B": "Modelo B · Probabilidad de subocupación por horas (ocupados)"}
LIMITE_INVERSION = 50.0      # % máximo de aumento de inversión en el control
LIMITE_TRASPASO = 2.0        # puntos de cierre de brecha por cada 1 % de inversión (máximo del control)


@dataclass(frozen=True)
class Base:
    """Resultados del artículo que alimentan el simulador (en puntos porcentuales)."""
    modelo: str
    p_narino: float
    p_resto: float
    diferencia: float
    explicado: float
    contribuciones: dict          # variable -> E_k
    errores: dict                 # variable -> error estándar bootstrap de E_k


def base_desde_tabla(ob: pd.DataFrame, modelo: str, especificacion: str = "logit") -> Base:
    t = ob[(ob["modelo"] == modelo) & (ob["especificacion"] == especificacion)].set_index("componente")
    contrib = {v: float(t.loc[f"explicado_{v}", "valor_pp"]) for v in VARIABLES[modelo]}
    err = {v: float(t.loc[f"explicado_{v}", "ee_pp"]) for v in VARIABLES[modelo]}
    return Base(modelo, float(t.loc["media_N", "valor_pp"]), float(t.loc["media_R", "valor_pp"]),
                float(t.loc["diferencia", "valor_pp"]), float(t.loc["explicado", "valor_pp"]), contrib, err)


def elasticidades(base: Base) -> pd.DataFrame:
    """Elasticidad de cierre por variable: cambio proporcional en P_Nariño si se cierra el 100 % de la brecha de composición."""
    filas = []
    for v, e in base.contribuciones.items():
        filas.append({"variable": ETIQUETAS[v], "clave": v, "contribucion_pp": e, "ee_pp": base.errores[v],
                      "efecto_cierre_total_pp": -e, "elasticidad_cierre": -e / base.p_narino,
                      "efecto_por_10pct_pp": -0.1 * e,
                      "significativa_95": abs(e) > 1.96 * base.errores[v]})
    return pd.DataFrame(filas)


def cierre_por_inversion(aumento_inversion_pct: float, traspaso: float) -> float:
    """Fracción de cierre de la brecha de informalidad implicada por el supuesto ilustrativo de inversión, acotada a [0, 1]."""
    aumento = float(np.clip(aumento_inversion_pct, 0, LIMITE_INVERSION))
    tr = float(np.clip(traspaso, 0, LIMITE_TRASPASO))
    return float(np.clip(aumento * tr / 100.0, 0.0, 1.0))


def efecto_largo_plazo(base: Base, cierres: dict) -> dict:
    """ΔP de largo plazo (pp) con su banda aproximada al 95 % (sin covarianzas entre componentes)."""
    s = {v: float(np.clip(cierres.get(v, 0.0), 0.0, 1.0)) for v in base.contribuciones}
    delta = -sum(s[v] * base.contribuciones[v] for v in s)
    ee = float(np.sqrt(sum((s[v] * base.errores[v]) ** 2 for v in s)))
    nueva = base.p_narino + delta
    return {"delta_pp": delta, "ee_pp": ee, "inf_pp": delta - 1.96 * ee, "sup_pp": delta + 1.96 * ee,
            "p_inicial": base.p_narino, "p_final": nueva, "cambio_relativo": delta / base.p_narino,
            "brecha_inicial": base.diferencia, "brecha_final": base.diferencia + delta,
            "cierre_brecha_pct": -delta / base.diferencia * 100 if base.diferencia else float("nan"),
            "por_variable": {v: -s[v] * base.contribuciones[v] for v in s}}


def trayectoria(delta_lp: float, vida_media: float, horizonte: int = 10, tipo: str = "permanente") -> pd.DataFrame:
    """Respuesta normalizada en el tiempo.

    permanente: y_t = ΔP_LP · (1 − ρ^t), parte de 0, alcanza la mitad en t = vida media y converge a ΔP_LP sin sobrepasarlo.
    transitorio: y_t = ΔP_LP · ρ^t, impulso que se disipa.
    ρ = 0,5^(1 / vida_media); la vida media se acota a [0,5; 10] años.
    """
    h = float(np.clip(vida_media, 0.5, 10.0))
    rho = 0.5 ** (1.0 / h)
    t = np.arange(0, int(np.clip(horizonte, 1, 20)) + 1)
    if tipo == "transitorio":
        y = delta_lp * rho ** t
    else:
        y = delta_lp * (1 - rho ** t)
    acumulado = 100 * y / delta_lp if delta_lp else np.zeros_like(y, dtype=float)
    return pd.DataFrame({"periodo": t, "respuesta_pp": y, "porcentaje_del_efecto": acumulado, "rho": rho})

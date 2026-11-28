"""Hallazgos del artículo calculados desde los datos de `data/articulo/`.

Todas las cifras que aparecen en los textos de lectura de la app salen de aquí, no se escriben a mano.
`scripts/auditoria.py` compara cada una con el valor publicado en el artículo.
"""
from __future__ import annotations

import pandas as pd


def _rango(serie: pd.Series) -> tuple[float, float]:
    return float(serie.min()), float(serie.max())


def calcular(ind: pd.DataFrame, zs: pd.DataFrame, ob: pd.DataFrame, val: pd.DataFrame) -> dict:
    """Devuelve un diccionario plano con los hallazgos (porcentajes y puntos porcentuales)."""
    H: dict = {}
    n = ind[ind["territorio"] == "Nariño"].set_index("anio").sort_index()
    c = ind[ind["territorio"] == "Colombia"].set_index("anio").sort_index()
    u = int(n.index.max())
    H["ultimo"] = u
    for k in ("LU1", "LU2", "LU3", "LU4", "Latencia", "TGP", "TO"):
        H[f"N_{k}"], H[f"C_{k}"] = float(n.loc[u, k]), float(c.loc[u, k])
    H["N_LU4_est"], H["C_LU4_est"] = float(n.loc[u, "LU4_estricta"]), float(c.loc[u, "LU4_estricta"])
    H["N_Lat_est"], H["C_Lat_est"] = float(n.loc[u, "Latencia_estricta"]), float(c.loc[u, "Latencia_estricta"])
    H["N_PET"], H["N_sub"] = float(n.loc[u, "PET"]), float(n.loc[u, "subutilizados"])

    m = n.index >= 2022                                    # periodo comparable (Marco 2018)
    H["lat_N"], H["lat_C"] = _rango(n.loc[m, "Latencia"]), _rango(c.loc[m, "Latencia"])
    razon = lambda s: s / (100 - s)
    H["razon_N"], H["razon_C"] = _rango(razon(n.loc[m, "Latencia"])), _rango(razon(c.loc[m, "Latencia"]))

    brecha = (n[["LU1", "LU2", "LU3", "LU4", "Latencia"]] - c[["LU1", "LU2", "LU3", "LU4", "Latencia"]]).round(2)
    brecha["LU4-LU1 N"] = (n["LU4"] - n["LU1"]).round(2)
    brecha["LU4-LU1 C"] = (c["LU4"] - c["LU1"]).round(2)
    H["tabla_brechas"] = brecha.reset_index()
    H["brecha_LU1"] = _rango(brecha["LU1"])               # todos los años
    H["brecha_LU4_desde2022"] = _rango(brecha.loc[brecha.index >= 2022, "LU4"])
    H["brecha_LU4_max_anio"] = int(brecha["LU4"].idxmax())
    H["LU1_siempre_negativa"] = bool((brecha["LU1"] < 0).all())
    H["LU3_siempre_negativa"] = bool((brecha["LU3"] < 0).all())
    H["LU2_positiva_desde2022"] = bool((brecha.loc[brecha.index >= 2022, "LU2"] > 0).all())
    H["LU4_positiva_desde2022"] = bool((brecha.loc[brecha.index >= 2022, "LU4"] > 0).all())
    H["LU4_estricta_N_mayor"] = bool((n.loc[m, "LU4_estricta"] > c.loc[m, "LU4_estricta"]).all())

    H["comp_C_D"], H["comp_C_SIH"] = _rango(c.loc[m, "pct_D"]), _rango(c.loc[m, "pct_SIH"])
    H["comp_N_D"], H["comp_N_SIH"] = _rango(n.loc[m, "pct_D"]), _rango(n.loc[m, "pct_SIH"])
    H["comp_FTP"] = _rango(pd.concat([n.loc[m, "pct_FTP"], c.loc[m, "pct_FTP"]]))

    z = zs.set_index(["categoria", "territorio"])
    for cat, clave in (("Cabecera", "cab"), ("Centros poblados y rural disperso", "rur"), ("Hombres", "hom"), ("Mujeres", "muj")):
        for ter, t in (("Nariño", "N"), ("Colombia", "C")):
            for k in ("TGP", "TO", "LU1", "LU4", "Latencia"):
                H[f"{clave}_{t}_{k}"] = float(z.loc[(cat, ter), k])
    H["muj_menos_hom_LU4_N"] = H["muj_N_LU4"] - H["hom_N_LU4"]
    H["muj_N_menos_C_LU4"] = H["muj_N_LU4"] - H["muj_C_LU4"]
    H["rur_menos_cab_lat_N"] = H["rur_N_Latencia"] - H["cab_N_Latencia"]

    t = ob.set_index(["modelo", "especificacion", "componente"])
    for mod in ("A", "B"):
        for esp in ("logit", "MLP"):
            g = lambda comp: float(t.loc[(mod, esp, comp), "valor_pp"])
            pre = f"ob{mod}_{esp}"
            H[f"{pre}_N"], H[f"{pre}_R"], H[f"{pre}_dif"] = g("media_N"), g("media_R"), g("diferencia")
            H[f"{pre}_exp"], H[f"{pre}_noexp"] = g("explicado"), g("no_explicado")
            H[f"{pre}_exp_pct"] = 100 * H[f"{pre}_exp"] / H[f"{pre}_dif"]
            H[f"{pre}_noexp_pct"] = 100 * H[f"{pre}_noexp"] / H[f"{pre}_dif"]
    for comp in ("SEXO", "EDAD_GRUPO", "ESCOLARIDAD", "ZONA", "ANIO"):
        H[f"obA_{comp}"] = float(t.loc[("A", "logit", f"explicado_{comp}"), "valor_pp"])
        H[f"obA_{comp}_ee"] = float(t.loc[("A", "logit", f"explicado_{comp}"), "ee_pp"])
    for comp in ("SEXO", "EDAD_GRUPO", "ESCOLARIDAD", "ZONA", "ANIO", "RAMA", "POSICION", "INFORMAL"):
        H[f"obB_{comp}"] = float(t.loc[("B", "logit", f"explicado_{comp}"), "valor_pp"])
        H[f"obB_{comp}_ee"] = float(t.loc[("B", "logit", f"explicado_{comp}"), "ee_pp"])

    v = val[val["indicador"] == "LU1"]
    H["dane_desv_max"] = float((v["valor_articulo"] - v["valor_dane"]).abs().max())
    H["dane_casos"] = int(len(v))
    return H

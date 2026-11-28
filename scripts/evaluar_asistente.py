"""Evaluación del asistente investigativo con preguntas de control.

Uso (desde la raíz del repositorio):
    python scripts/evaluar_asistente.py            # resumen por tipo de pregunta
    python scripts/evaluar_asistente.py --detalle  # además, cada respuesta

El conjunto de ajuste `data/auditoria/evaluacion_asistente.json` tiene 40 preguntas en ocho tipos: conceptos, resultados del
artículo, cifras de las tablas, departamentos, preguntas en inglés, preguntas de seguimiento, funcionamiento de la app y
preguntas ajenas al artículo, que deben rechazarse. Una respuesta es correcta si contiene alguno de los textos esperados
(en modo extractivo, sin clave de API). También se mide el acierto de la recuperación (algún pasaje recuperado contiene
la respuesta) y el rango recíproco medio (MRR) del primer pasaje que la contiene. El conjunto de control
`evaluacion_asistente_control.json` (17 preguntas) se redactó aparte para medir si la mejora generaliza.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from src import asistente, datos  # noqa: E402

AUD = RAIZ / "data" / "auditoria"
CASOS = AUD / "evaluacion_asistente.json"                 # conjunto de ajuste (40 preguntas)
CONTROL = AUD / "evaluacion_asistente_control.json"       # conjunto de control redactado aparte (17 preguntas)
# Resultado de la versión anterior del asistente (BM25 sobre el texto, sin fichas ni seguimiento), medido con estos
# mismos conjuntos antes de la mejora (noviembre de 2026).
LINEA_BASE = {"ajuste": "21 de 40", "control": "10 de 17"}


def indice() -> asistente.Indice:
    fichas = asistente.construir_fichas(datos.indicadores(), datos.zona_sexo(), datos.disimilitud(), datos.oaxaca(),
                                        datos.validacion(), datos.departamental())
    return asistente.Indice(datos.corpus() + asistente.NOTAS_APP + fichas)


def evaluar(idx: asistente.Indice | None = None, k: int = 6, ruta: Path | None = None) -> dict:
    idx = idx or indice()
    casos = json.loads((ruta or CASOS).read_text(encoding="utf-8"))
    filas, por_tipo = [], {}
    for c in casos:
        consultas: list[str] = []                       # el historial se interpreta en orden, como en la app
        for previa in c.get("historial", []):
            consultas.append(asistente.consultar(idx, previa, consultas, k)["consulta"])
        r = asistente.consultar(idx, c["pregunta"], consultas, k)
        resp = asistente.respuesta_extractiva(r["hits"], r["q"], ent=r["ent"], idioma=r["idioma"]) if r["hits"] else ""
        if c["tipo"] == "fuera":
            ok, rango = not resp, None
        else:
            ok = any(e in resp for e in c["esperado"])
            rango = next((j + 1 for j, h in enumerate(r["hits"]) if any(e in h["text"] for e in c["esperado"])), None)
        t = por_tipo.setdefault(c["tipo"], {"n": 0, "ok": 0})
        t["n"] += 1
        t["ok"] += ok
        filas.append({"tipo": c["tipo"], "pregunta": c["pregunta"], "ok": ok, "rango": rango,
                      "consulta": r["consulta"] if r["reformulada"] else "", "respuesta": resp[:240]})
    dentro = [f for f in filas if f["tipo"] != "fuera"]
    return {"n": len(filas), "aciertos": sum(f["ok"] for f in filas),
            "exactitud": sum(f["ok"] for f in filas) / len(filas),
            "recuperacion_k": sum(f["rango"] is not None for f in dentro) / len(dentro),
            "mrr": sum(1 / f["rango"] for f in dentro if f["rango"]) / len(dentro),
            "por_tipo": por_tipo, "filas": filas}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--detalle", action="store_true")
    ap.add_argument("--guardar", action="store_true", help="escribe data/auditoria/evaluacion_asistente_resultados.json")
    a = ap.parse_args()
    idx = indice()
    salida = {"linea_base": LINEA_BASE}
    for nombre, ruta in (("ajuste", CASOS), ("control", CONTROL)):
        res = evaluar(idx, ruta=ruta)
        salida[nombre] = res
        print(f"[{nombre}] exactitud {res['aciertos']}/{res['n']} ({res['exactitud']:.1%}) · "
              f"recuperación@6 {res['recuperacion_k']:.1%} · MRR {res['mrr']:.3f}")
        for t, v in res["por_tipo"].items():
            print(f"  {t:<13} {v['ok']}/{v['n']}")
        for f in res["filas"]:
            if a.detalle or not f["ok"]:
                print(("  OK   " if f["ok"] else "  FALLA"), f["tipo"], "·", f["pregunta"], "→", f["respuesta"][:150])
    if a.guardar:
        (AUD / "evaluacion_asistente_resultados.json").write_text(json.dumps(salida, ensure_ascii=False, indent=1), encoding="utf-8")
        print("Guardado en data/auditoria/evaluacion_asistente_resultados.json")

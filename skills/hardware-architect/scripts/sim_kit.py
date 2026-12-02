#!/usr/bin/env python3
"""Kit de simulación de Mr. Hardware (importable).

    import sys; sys.path.insert(0, "<ruta>/scripts")
    from sim_kit import Variante, comparar, monte_carlo, barrido, tabla_md, grafico_variantes

Idea: cada variante es una función modelo(params, escenario) -> dict de métricas.
Los criterios dicen qué métrica debe ser >= o <= un umbral para PASA.

Ejemplo mínimo (correr este archivo):
    python sim_kit.py
"""
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Tuple

import numpy as np

Metricas = Dict[str, float]


@dataclass
class Variante:
    nombre: str
    modelo: Callable[[dict, dict], Metricas]
    params: dict = field(default_factory=dict)


# criterio: (metrica, ">=" | "<=", umbral)
Criterio = Tuple[str, str, float]


def cumple(m: Metricas, criterios: List[Criterio]) -> Tuple[bool, List[str]]:
    fallas = []
    for k, op, u in criterios:
        v = m.get(k, np.nan)
        ok = (v >= u) if op == ">=" else (v <= u)
        if not ok:
            fallas.append(f"{k}={v:.3g} (necesita {op} {u})")
    return not fallas, fallas


def comparar(variantes: List[Variante], escenarios: Dict[str, dict], criterios: List[Criterio]):
    """Devuelve {variante: {escenario: (metricas, pasa, fallas)}}."""
    res = {}
    for v in variantes:
        res[v.nombre] = {}
        for en, esc in escenarios.items():
            m = v.modelo(v.params, esc)
            ok, f = cumple(m, criterios)
            res[v.nombre][en] = (m, ok, f)
    return res


def monte_carlo(modelo, params: dict, escenario: dict, tolerancias: Dict[str, Tuple[str, float, float]],
                criterios: List[Criterio], n: int = 3000, semilla: int = 1):
    """tolerancias: {clave: ("uniforme"|"normal", a, b)} aplicadas como multiplicador o valor.
    - ("uniforme", 0.9, 1.1): multiplica el valor base por U(0.9, 1.1)
    - ("normal", 1.0, 0.05): multiplica por N(1.0, 0.05)
    - ("valor_uniforme", lo, hi): reemplaza por U(lo, hi)
    Busca la clave primero en params y luego en escenario.
    Devuelve (tasa_falla_%, percentiles por métrica {k: (p5, p50, p95)})."""
    rng = np.random.default_rng(semilla)
    fallas, acum = 0, {}
    for _ in range(n):
        p, e = dict(params), dict(escenario)
        for k, (tipo, a, b) in tolerancias.items():
            dst = p if k in p else e
            if tipo == "uniforme":
                dst[k] = dst[k] * rng.uniform(a, b)
            elif tipo == "normal":
                dst[k] = dst[k] * rng.normal(a, b)
            elif tipo == "valor_uniforme":
                dst[k] = rng.uniform(a, b)
        m = modelo(p, e)
        ok, _ = cumple(m, criterios)
        fallas += not ok
        for k, v in m.items():
            acum.setdefault(k, []).append(v)
    pct = {k: tuple(np.percentile(v, [5, 50, 95])) for k, v in acum.items()}
    return 100.0 * fallas / n, pct


def barrido(modelo, params: dict, escenario: dict, clave: str, valores, objetivo: str,
            criterios: List[Criterio], maximizar: bool = True):
    """Optimiza un parámetro. Avisa si el óptimo queda en el borde del rango."""
    mejor = None
    for x in valores:
        p = dict(params); p[clave] = x
        m = modelo(p, escenario)
        ok, _ = cumple(m, criterios)
        if not ok:
            continue
        val = m[objetivo] if maximizar else -m[objetivo]
        if mejor is None or val > mejor[0]:
            mejor = (val, x, m)
    if mejor is None:
        return None, None, "Ningún valor cumple los criterios: cambia la arquitectura."
    borde = mejor[1] in (valores[0], valores[-1])
    aviso = "ÓPTIMO EN EL BORDE: amplía el rango." if borde else "ok"
    return mejor[1], mejor[2], aviso


def tabla_md(res, metricas: List[str]) -> str:
    esc = list(next(iter(res.values())).keys())
    filas = ["| Variante | Escenario | " + " | ".join(metricas) + " | Resultado |",
             "|---" * (len(metricas) + 3) + "|"]
    for v, d in res.items():
        for e in esc:
            m, ok, f = d[e]
            vals = " | ".join(f"{m.get(k, float('nan')):.3g}" for k in metricas)
            filas.append(f"| {v} | {e} | {vals} | {'✅ PASA' if ok else '❌ ' + '; '.join(f)} |")
    return "\n".join(filas)


def grafico_variantes(res, metrica: str, ruta: str, titulo: str = "", umbral: float = None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    variantes = list(res)
    esc = list(res[variantes[0]])
    x = np.arange(len(variantes)); w = 0.8 / len(esc)
    fig, ax = plt.subplots(figsize=(7, 4))
    for i, e in enumerate(esc):
        ax.bar(x + (i - (len(esc) - 1) / 2) * w, [res[v][e][0][metrica] for v in variantes], w, label=e)
    if umbral is not None:
        ax.axhline(umbral, color="r", ls="--", lw=1)
    ax.set_xticks(x, variantes, fontsize=9)
    ax.set_ylabel(metrica); ax.set_title(titulo or metrica)
    ax.legend(fontsize=8); ax.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(ruta, dpi=150)
    return ruta


if __name__ == "__main__":
    # Ejemplo: ¿qué batería deja volar más a un dron de 250 g?
    g = 9.81
    def dron(p, e):
        masa = p["masa_base"] + p["masa_bat"]
        A_rotor = 4 * np.pi * 0.0381 ** 2             # 4 hélices de 3"
        P_hover = (masa * g) ** 1.5 / np.sqrt(2 * 1.2 * A_rotor) / 0.45   # teoría de momento / eficiencia total
        return {"autonomia_min": 0.8 * p["Wh"] / P_hover * 60 * e["eficiencia"],
                "empuje_peso": p["empuje_max"] / (masa * g)}
    var = [Variante("2S 1000", dron, dict(masa_base=.17, masa_bat=.06, Wh=7.4, empuje_max=8)),
           Variante("3S 650", dron, dict(masa_base=.17, masa_bat=.055, Wh=7.2, empuje_max=11)),
           Variante("3S 1000", dron, dict(masa_base=.17, masa_bat=.085, Wh=11.1, empuje_max=11))]
    esc = {"nominal": {"eficiencia": 1.0}, "frio/viento": {"eficiencia": 0.75}}
    crit = [("empuje_peso", ">=", 2.0), ("autonomia_min", ">=", 4)]
    r = comparar(var, esc, crit)
    print(tabla_md(r, ["autonomia_min", "empuje_peso"]))
    tasa, pct = monte_carlo(dron, var[2].params, esc["nominal"],
                            {"masa_base": ("uniforme", .9, 1.1), "eficiencia": ("valor_uniforme", .7, 1.0)}, crit)
    print(f"\nMonte Carlo 3S 1000: fallas {tasa:.1f} %, autonomía p5-p95 {pct['autonomia_min'][0]:.1f}-{pct['autonomia_min'][2]:.1f} min")

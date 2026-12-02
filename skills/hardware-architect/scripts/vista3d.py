#!/usr/bin/env python3
"""Vista 3D de Mr. Hardware: isométrica + explosionada (PNG) y modelo .obj a partir de bloques.

Uso:  python vista3d.py vista.json salida   -> salida_iso.png, salida_explosion.png, salida.obj

Formato de vista.json (medidas en mm; pos = esquina mínima de la caja o centro de la base del cilindro):
{
  "titulo": "Robot de 2 ruedas",
  "piezas": [
    {"nombre": "Chasis", "tipo": "caja", "dim": [140, 120, 3], "pos": [0, 0, 0], "color": "#37474F"},
    {"nombre": "EDF 50 mm", "tipo": "cilindro", "diam": 55, "alto": 34, "pos": [70, 60, 3], "color": "#FBC02D"},
    {"nombre": "Batería", "tipo": "caja", "dim": [60, 30, 22], "pos": [10, 45, 3], "color": "#FF7043",
     "explosion": [0, 0, 40]}
  ]
}
"alpha" (opcional, 0-1): transparencia, útil para carcasas.
"explosion" (opcional): desplazamiento en mm para la vista explosionada; por defecto se separa en Z por capas.
"""
import json
import sys
import warnings

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

warnings.filterwarnings("ignore", category=RuntimeWarning, module="mpl_toolkits")


def caja(dim, pos):
    x, y, z = pos; a, b, c = dim
    v = np.array([[x, y, z], [x+a, y, z], [x+a, y+b, z], [x, y+b, z],
                  [x, y, z+c], [x+a, y, z+c], [x+a, y+b, z+c], [x, y+b, z+c]], float)
    caras = [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 5], [0, 3, 7, 4]]
    return v, caras


def cilindro(d, h, pos, n=28):
    cx, cy, z = pos; r = d / 2
    ang = np.linspace(0, 2 * np.pi, n, endpoint=False)
    abajo = [[cx + r*np.cos(t), cy + r*np.sin(t), z] for t in ang]
    arriba = [[cx + r*np.cos(t), cy + r*np.sin(t), z + h] for t in ang]
    v = np.array(abajo + arriba, float)
    caras = [list(range(n)), list(range(n, 2*n))]
    caras += [[i, (i+1) % n, n + (i+1) % n, n + i] for i in range(n)]
    return v, caras


def geometria(p, desplazo=(0, 0, 0)):
    pos = np.array(p["pos"], float) + np.array(desplazo, float)
    if p.get("tipo", "caja") == "cilindro":
        return cilindro(p["diam"], p["alto"], pos)
    return caja(p["dim"], pos)


def dibujar(piezas, ruta, titulo, explosion=False):
    from matplotlib.colors import to_rgba
    fig = plt.figure(figsize=(7, 6))
    ax = fig.add_subplot(111, projection="3d")
    caras_all, colores, todos, etiquetas = [], [], [], []
    for i, p in enumerate(piezas):
        d = p.get("explosion", (0, 0, 25 * i)) if explosion else (0, 0, 0)
        v, caras = geometria(p, d)
        todos.append(v)
        rgba = to_rgba(p.get("color", "#90A4AE"), p.get("alpha", 0.95))
        for c in caras:
            caras_all.append(v[c]); colores.append(rgba)
        cx, cy, _ = v.mean(axis=0)
        etiquetas.append((cx, cy, v[:, 2].max() + 3, p["nombre"]))
    # una sola colección: matplotlib ordena todas las caras juntas por profundidad
    ax.add_collection3d(Poly3DCollection(caras_all, facecolors=colores,
                                         edgecolor="#263238", linewidths=0.4))
    for x, y, z, t in etiquetas:
        ax.text(x, y, z, t, fontsize=7, ha="center", zorder=10)
    allv = np.vstack(todos)
    mn, mx = allv.min(0), allv.max(0)
    marg = 0.08 * (mx - mn).max()
    mn, mx = mn - marg, mx + marg
    ax.set_xlim(mn[0], mx[0]); ax.set_ylim(mn[1], mx[1]); ax.set_zlim(mn[2], mx[2])
    ax.set_box_aspect(tuple(np.maximum(mx - mn, 1e-6)))
    ax.view_init(elev=28, azim=-55)
    ax.set_xlabel("X mm", fontsize=8); ax.set_ylabel("Y mm", fontsize=8); ax.set_zlabel("Z mm", fontsize=8)
    ax.tick_params(labelsize=7)
    ax.set_title(titulo + (" — vista explosionada" if explosion else " — vista isométrica"), fontsize=11)
    fig.tight_layout(); fig.savefig(ruta, dpi=150); plt.close(fig)


def exportar_obj(piezas, ruta):
    lineas, base = [], 1
    for p in piezas:
        v, caras = geometria(p)
        lineas.append(f"o {p['nombre'].replace(' ', '_')}")
        lineas += [f"v {x:.3f} {y:.3f} {z:.3f}" for x, y, z in v]
        lineas += ["f " + " ".join(str(base + i) for i in c) for c in caras]
        base += len(v)
    open(ruta, "w", encoding="utf-8").write("\n".join(lineas) + "\n")


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    d = json.load(open(sys.argv[1], encoding="utf-8"))
    base, titulo, piezas = sys.argv[2], d.get("titulo", "Diseño"), d["piezas"]
    dibujar(piezas, base + "_iso.png", titulo)
    dibujar(piezas, base + "_explosion.png", titulo, explosion=True)
    exportar_obj(piezas, base + ".obj")
    print(f"Listo: {base}_iso.png  {base}_explosion.png  {base}.obj")


if __name__ == "__main__":
    main()

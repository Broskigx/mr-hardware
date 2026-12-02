#!/usr/bin/env python3
"""Diagrama de conexiones de Mr. Hardware.

Uso:  python diagrama.py conexiones.json salida      -> salida.png + salida.svg (+ salida.dot)

Formato de conexiones.json:
{
  "titulo": "Mi robot — Diagrama de conexiones",
  "nodos": [
    {"id": "bat", "label": "Batería LiPo 3S 850 mAh", "grupo": "energia"},
    {"id": "mcu", "label": "XIAO ESP32S3", "grupo": "control",
     "pines": ["D0 ← batería", "D1 → ESC"]}
  ],
  "aristas": [
    {"de": "bat", "a": "esc", "tipo": "power+gnd", "label": "14 AWG"},
    {"de": "mcu", "a": "esc", "tipo": "signal", "label": "D1 → señal"}
  ]
}
grupos: energia, potencia, control, actuador, sensor, audio, comunicacion, mecanico, otro
tipos:  power, gnd, power+gnd, signal, motor, fase, opcional
"""
import json
import shutil
import subprocess
import sys
from html import escape

COLOR_GRUPO = {
    "energia": "#FFE0B2", "potencia": "#FFF59D", "control": "#C8E6C9",
    "actuador": "#D1C4E9", "sensor": "#F8BBD0", "audio": "#B3E5FC",
    "comunicacion": "#B2DFDB", "mecanico": "#CFD8DC", "otro": "#EEEEEE",
}
ESTILO_TIPO = {
    "power": 'color="#D32F2F"', "gnd": 'color="#212121"',
    "power+gnd": 'color="#D32F2F:#212121"', "signal": 'color="#1565C0"',
    "motor": 'color="#6A1B9A"', "fase": 'color="#F9A825"',
    "opcional": 'color="#757575", style=dashed',
}


def a_dot(d):
    out = [
        "digraph G {",
        f'  graph [rankdir=LR, bgcolor="white", fontname="Helvetica", fontsize=22, labelloc=t, '
        f'label="{escape(d.get("titulo", "Diagrama de conexiones"))}\\n(rojo = +, negro = GND, azul = señal)", '
        'pad=0.4, nodesep=0.5, ranksep=1.1];',
        '  node [shape=box, style="rounded,filled", fontname="Helvetica", fontsize=13, color="#555555"];',
        '  edge [fontname="Helvetica", fontsize=11, penwidth=2];',
    ]
    for n in d["nodos"]:
        color = COLOR_GRUPO.get(n.get("grupo", "otro"), COLOR_GRUPO["otro"])
        if n.get("pines"):
            pines = "<BR/>".join(escape(p) for p in n["pines"])
            label = f'<<B>{escape(n["label"])}</B><BR/><FONT POINT-SIZE="11">{pines}</FONT>>'
        else:
            label = '"' + escape(n["label"]).replace("\n", "\\n") + '"'
        out.append(f'  "{n["id"]}" [label={label}, fillcolor="{color}"];')
    ids = {n["id"] for n in d["nodos"]}
    for e in d["aristas"]:
        for k in ("de", "a"):
            if e[k] not in ids:
                raise SystemExit(f"Arista con nodo desconocido: {e[k]!r}")
        estilo = ESTILO_TIPO.get(e.get("tipo", "signal"), ESTILO_TIPO["signal"])
        lab = escape(e.get("label", "")).replace("\n", "\\n")
        out.append(f'  "{e["de"]}" -> "{e["a"]}" [{estilo}, label="{lab}"];')
    out.append("}")
    return "\n".join(out)


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as f:
        d = json.load(f)
    base = sys.argv[2]
    dot_src = a_dot(d)
    with open(base + ".dot", "w", encoding="utf-8") as f:
        f.write(dot_src)
    if not shutil.which("dot"):
        print(f"Graphviz no está instalado: dejé {base}.dot (ábrelo en https://dreampuf.github.io/GraphvizOnline)")
        return
    subprocess.run(["dot", "-Tpng", "-Gdpi=130", base + ".dot", "-o", base + ".png"], check=True)
    subprocess.run(["dot", "-Tsvg", base + ".dot", "-o", base + ".svg"], check=True)
    print(f"Listo: {base}.png  {base}.svg  {base}.dot")


if __name__ == "__main__":
    main()

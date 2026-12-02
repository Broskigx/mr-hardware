#!/usr/bin/env python3
"""BOM y precios de Mr. Hardware.

Uso:  python bom.py bom.csv [salida.md]

Columnas de bom.csv (encabezado obligatorio):
pieza,spec,cantidad,precio_unit,moneda,tienda,url,confianza
- cantidad puede llevar unidad: "2", "0.5 m", "50 cm"
- precio_unit es el precio por unidad de compra; si la línea es un kit, cantidad=1
- confianza: ALTA / MEDIA / BAJA / VERIFICAR

Salida: lista simple ("Pieza (spec) — Cantidad N"), tabla de precios y total por moneda.
"""
import csv
import re
import sys
from collections import defaultdict


def cantidad_num(txt):
    m = re.match(r"\s*([0-9]+(?:[.,][0-9]+)?)", txt or "")
    return float(m.group(1).replace(",", ".")) if m else 1.0


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    filas = list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
    falt = {"pieza", "spec", "cantidad", "precio_unit"} - set(filas[0] if filas else {})
    if falt:
        raise SystemExit(f"Faltan columnas: {falt}")

    lista = ["## Lista de materiales", ""]
    for f in filas:
        spec = f" ({f['spec']})" if f.get("spec") else ""
        lista.append(f"- {f['pieza']}{spec} — Cantidad {f['cantidad']}")

    tabla = ["", "## Precios", "",
             "| Pieza | Unit. | Cant. | Subtotal | Tienda |", "|---|---|---|---|---|"]
    totales = defaultdict(float)
    dudosos = []
    for f in filas:
        pu = float(f.get("precio_unit") or 0)
        q = cantidad_num(f["cantidad"])
        # unidades de largo: el precio_unit se toma por la cantidad comprada como kit
        if re.search(r"[a-zA-Z]", f["cantidad"] or ""):
            q = 1.0
        sub = pu * q
        mon = f.get("moneda") or "USD"
        totales[mon] += sub
        tienda = f.get("tienda", "")
        if f.get("url"):
            tienda = f"[{tienda or 'link'}]({f['url']})"
        marca = " [VERIFICAR]" if (f.get("confianza", "").upper() in ("VERIFICAR", "BAJA")) else ""
        if marca:
            dudosos.append(f["pieza"])
        tabla.append(f"| {f['pieza']}{marca} | {pu:.2f} | {f['cantidad']} | {sub:.2f} | {tienda} |")
    for mon, t in totales.items():
        tabla.append(f"| **Total {mon}** | | | **{t:.2f}** | |")
    if dudosos:
        tabla += ["", "Precios por confirmar: " + ", ".join(dudosos)]

    texto = "\n".join(lista + tabla) + "\n"
    if len(sys.argv) > 2:
        open(sys.argv[2], "w", encoding="utf-8").write(texto)
    print(texto)


if __name__ == "__main__":
    main()

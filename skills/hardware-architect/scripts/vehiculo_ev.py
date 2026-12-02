#!/usr/bin/env python3
"""Dimensionado de vehículo eléctrico de Mr. Hardware: energía, batería, potencia y aceleración.

Uso:
  python vehiculo_ev.py --autonomia_km 400 --masa_sin_bateria_kg 1150 --CdA 0.55 --Crr 0.009 \
      --v_crucero_kmh 100 --v_max_kmh 160 --t_0a100_s 7 [--celda nmc21700|lfp_prismatica|modulo_ev] [--grafico salida.png]

Itera la masa porque la batería pesa: más autonomía → más batería → más masa → más consumo.
Salida: consumo (Wh/km) por velocidad, kWh necesarios, celdas en S×P, masa del pack, potencia y par.
"""
import argparse
import math

g, rho_aire = 9.81, 1.20

CELDAS = {
    # Wh/kg a nivel de pack (incluye estructura, BMS y refrigeración), V nominal por celda, Ah, kg por celda
    "nmc21700": dict(pack_Wh_kg=170, V=3.6, Ah=5.0, kg=0.070),
    "lfp_prismatica": dict(pack_Wh_kg=130, V=3.2, Ah=280.0, kg=5.4),
    "modulo_ev": dict(pack_Wh_kg=150, V=3.7, Ah=60.0, kg=0.9),
}


def potencia_crucero(masa, v, CdA, Crr, eta=0.85, auxiliares_W=600):
    F = 0.5 * rho_aire * CdA * v**2 + Crr * masa * g
    return F * v / eta + auxiliares_W


def dimensionar(autonomia_km, masa_base, CdA, Crr, v_kmh, v_max_kmh, t0100, celda, util=0.90, reserva=0.10, V_obj=400):
    c = CELDAS[celda]
    masa = masa_base + 300
    for _ in range(50):
        v = v_kmh / 3.6
        Wh_km = potencia_crucero(masa, v, CdA, Crr) / v / 3.6
        kWh_util = Wh_km * autonomia_km * (1 + reserva) / 1000
        kWh_bruto = kWh_util / util
        masa_pack = kWh_bruto * 1000 / c["pack_Wh_kg"]
        nueva = masa_base + masa_pack + 75  # + conductor
        if abs(nueva - masa) < 0.5:
            break
        masa = nueva
    S = round(V_obj / c["V"])
    Wh_celda = c["V"] * c["Ah"]
    P = math.ceil(kWh_bruto * 1000 / (S * Wh_celda))
    V_pack = S * c["V"]
    # potencia: máximo de (aceleración 0-100) y (v_max)
    v100 = 100 / 3.6
    # potencia ideal a potencia constante = m·v²/(2t); ×1,9 por límite de tracción/par a baja velocidad,
    # pérdidas y resistencias (calibrado con EVs de producción: masa, 0-100 y potencia pico publicados)
    P_acel = 1.9 * masa * v100**2 / (2 * t0100)
    P_vmax = potencia_crucero(masa, v_max_kmh / 3.6, CdA, Crr, auxiliares_W=0)
    P_motor = max(P_acel, P_vmax) * 1.1
    I_pico = P_motor / (V_pack * 0.95)
    return dict(masa_total_kg=masa, consumo_Wh_km=Wh_km, kWh_utiles=kWh_util, kWh_bruto=kWh_bruto,
                masa_pack_kg=masa_pack, configuracion=f"{S}S{P}P", V_pack=V_pack,
                kWh_real=S * P * Wh_celda / 1000, P_motor_kW=P_motor / 1000, I_pico_A=I_pico,
                C_pico=I_pico / (P * c["Ah"]),
                nota_C="revisa que la celda elegida aguante este C pico (datasheet)", autonomia_real_km=S * P * Wh_celda * util / (1 + reserva) / Wh_km)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--autonomia_km", type=float, default=400)
    ap.add_argument("--masa_sin_bateria_kg", type=float, default=1150)
    ap.add_argument("--CdA", type=float, default=0.55, help="Cd × área frontal (m²); compacto ~0,55-0,65; deportivo ~0,45")
    ap.add_argument("--Crr", type=float, default=0.009)
    ap.add_argument("--v_crucero_kmh", type=float, default=100)
    ap.add_argument("--v_max_kmh", type=float, default=160)
    ap.add_argument("--t_0a100_s", type=float, default=7)
    ap.add_argument("--celda", default="nmc21700", choices=CELDAS)
    ap.add_argument("--grafico")
    x = ap.parse_args()
    r = dimensionar(x.autonomia_km, x.masa_sin_bateria_kg, x.CdA, x.Crr, x.v_crucero_kmh, x.v_max_kmh, x.t_0a100_s, x.celda)
    for k, v in r.items():
        print(f"{k}: {v:.1f}" if isinstance(v, float) else f"{k}: {v}")
    print("\nConsumo por velocidad (con la masa final):")
    for vk in (50, 80, 100, 120, 130):
        v = vk / 3.6
        print(f"  {vk} km/h: {potencia_crucero(r['masa_total_kg'], v, x.CdA, x.Crr) / v / 3.6:.0f} Wh/km")
    if x.grafico:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        ks = list(range(100, 701, 50))
        fig, ax = plt.subplots(figsize=(7, 4))
        for celda in CELDAS:
            ax.plot(ks, [dimensionar(k, x.masa_sin_bateria_kg, x.CdA, x.Crr, x.v_crucero_kmh, x.v_max_kmh, x.t_0a100_s, celda)["masa_pack_kg"] for k in ks], "o-", label=celda)
        ax.axvline(x.autonomia_km, color="r", ls="--", lw=1)
        ax.set_xlabel(f"Autonomía a {x.v_crucero_kmh:.0f} km/h (km)"); ax.set_ylabel("Masa del pack (kg)")
        ax.set_title("Batería necesaria según autonomía"); ax.grid(alpha=.3); ax.legend(fontsize=8)
        fig.tight_layout(); fig.savefig(x.grafico, dpi=150)
        print(f"\nGráfico: {x.grafico}")


if __name__ == "__main__":
    main()

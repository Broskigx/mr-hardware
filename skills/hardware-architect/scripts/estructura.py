#!/usr/bin/env python3
"""Cálculos estructurales de Mr. Hardware (unidades SI: N, m, Pa; salidas en mm, MPa, N·m).

Uso por línea de comandos:
  python estructura.py perno M10 10.9 [--K 0.2] [--carga_kN 12] [--corte]
  python estructura.py soldadura --pierna_mm 5 --largo_mm 80 --carga_kN 20
  python estructura.py tubo --D_mm 25.4 --t_mm 1.65 --L_mm 600 --material 4130 --carga_N 1500 [--apoyo voladizo|biapoyada]
  python estructura.py columna --D_mm 25.4 --t_mm 1.65 --L_mm 800 --material 4130 --carga_kN 10 [--K 1.0]
  python estructura.py presion --D_mm 90 --t_mm 0.35 --P_bar 6 --material PET
  python estructura.py tabla_pernos 8.8

Importable:  from estructura import perno, soldadura_filete, tubo_flexion, columna_euler, recipiente_presion, MATERIALES
"""
import argparse
import math

# densidad kg/m3, E Pa, fluencia Pa
MATERIALES = {
    "S235": (7850, 200e9, 235e6), "S355": (7850, 210e9, 355e6),
    "4130": (7850, 205e9, 435e6), "inox304": (8000, 193e9, 215e6),
    "6061-T6": (2700, 69e9, 276e6), "6061-soldado": (2700, 69e9, 110e6),
    "7075-T6": (2810, 72e9, 500e6), "Ti6Al4V": (4430, 114e9, 880e6),
    "CFRP-quasi": (1550, 50e9, 500e6), "CFRP-UD": (1550, 135e9, 1200e6),
    "PETG": (1270, 2.0e9, 50e6), "PLA": (1240, 3.5e9, 55e6), "PA12": (1010, 1.7e9, 48e6),
    "PET": (1380, 2.8e9, 55e6), "PC": (1200, 2.3e9, 60e6),
}
AREA_RESISTENTE = {"M3": 5.03, "M4": 8.78, "M5": 14.2, "M6": 20.1, "M8": 36.6, "M10": 58.0,
                   "M12": 84.3, "M14": 115, "M16": 157, "M20": 245, "M24": 353}  # mm2
CLASES = {"8.8": (580e6, 800e6), "10.9": (830e6, 1040e6), "12.9": (970e6, 1220e6), "A2-70": (450e6, 700e6)}


def perno(metrica="M8", clase="8.8", K=0.20, carga_N=None, corte=False):
    """Precarga al 75 % de la resistencia de prueba y torque T = K·F·d."""
    d = float(metrica.upper().lstrip("M")) / 1000
    As = AREA_RESISTENTE[metrica.upper()] * 1e-6
    Sp, Su = CLASES[clase]
    F = 0.75 * Sp * As
    T = K * F * d
    r = dict(metrica=metrica, clase=clase, precarga_kN=F / 1e3, torque_Nm=T,
             rotura_tracción_kN=Su * As / 1e3)
    if carga_N:
        if corte:
            cap = 0.6 * Su * As / 1.25          # corte en la rosca con coef. parcial 1,25
            r["FS_corte"] = cap / carga_N
        else:
            r["FS_separación"] = F / carga_N    # la junta no se abre si F > carga externa
            r["FS_rotura"] = Su * As / (F + 0.25 * carga_N) if carga_N else None
    return r


def soldadura_filete(pierna_mm, largo_mm, carga_N, admisible_MPa=145):
    """Filete con electrodo E70 (AISC: 0,30·482 MPa ≈ 145 MPa en la garganta)."""
    a = 0.707 * pierna_mm
    area = a * largo_mm  # mm2
    tau = carga_N / area  # MPa
    return dict(garganta_mm=a, esfuerzo_MPa=tau, admisible_MPa=admisible_MPa, FS=admisible_MPa / tau)


def tubo_props(D, t):
    d = D - 2 * t
    A = math.pi / 4 * (D**2 - d**2)
    I = math.pi / 64 * (D**4 - d**4)
    return A, I


def tubo_flexion(D_mm, t_mm, L_mm, material, carga_N, apoyo="voladizo"):
    rho, E, Sy = MATERIALES[material]
    D, t, L = D_mm / 1e3, t_mm / 1e3, L_mm / 1e3
    A, I = tubo_props(D, t)
    if apoyo == "voladizo":
        M, defl = carga_N * L, carga_N * L**3 / (3 * E * I)
    else:  # biapoyada con carga al centro
        M, defl = carga_N * L / 4, carga_N * L**3 / (48 * E * I)
    sigma = M * (D / 2) / I
    return dict(esfuerzo_MPa=sigma / 1e6, FS=Sy / sigma, deflexion_mm=defl * 1e3,
                masa_g=rho * A * L * 1e3)


def columna_euler(D_mm, t_mm, L_mm, material, carga_N, K=1.0):
    rho, E, Sy = MATERIALES[material]
    D, t, L = D_mm / 1e3, t_mm / 1e3, L_mm / 1e3
    A, I = tubo_props(D, t)
    Pcr = math.pi**2 * E * I / (K * L) ** 2
    Pfl = Sy * A
    critica = min(Pcr, Pfl)
    return dict(carga_pandeo_kN=Pcr / 1e3, carga_fluencia_kN=Pfl / 1e3, FS=critica / carga_N,
                modo="pandeo" if Pcr < Pfl else "fluencia")


def recipiente_presion(D_mm, t_mm, P_bar, material, FS_requerido=4.0):
    """Cilindro de pared delgada: esfuerzo de anillo σ = P·r/t (conservador: usa fluencia, no estallido real)."""
    rho, E, Sy = MATERIALES[material]
    P = P_bar * 1e5
    sigma = P * (D_mm / 2) / t_mm  # Pa (mm se cancelan)
    P_fluencia = Sy * t_mm / (D_mm / 2) / 1e5
    return dict(esfuerzo_anillo_MPa=sigma / 1e6, FS=Sy / sigma, P_fluencia_bar=P_fluencia,
                P_max_segura_bar=P_fluencia / FS_requerido,
                veredicto="PASA" if Sy / sigma >= FS_requerido else "FALLA (FS < %.0f)" % FS_requerido)


def _fmt(d):
    return "\n".join(f"  {k}: {v:.3g}" if isinstance(v, float) else f"  {k}: {v}" for k, v in d.items())


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("perno"); a.add_argument("metrica"); a.add_argument("clase")
    a.add_argument("--K", type=float, default=0.2); a.add_argument("--carga_kN", type=float); a.add_argument("--corte", action="store_true")
    b = sub.add_parser("soldadura"); b.add_argument("--pierna_mm", type=float, required=True)
    b.add_argument("--largo_mm", type=float, required=True); b.add_argument("--carga_kN", type=float, required=True)
    c = sub.add_parser("tubo")
    for k in ("D_mm", "t_mm", "L_mm", "carga_N"):
        c.add_argument("--" + k, type=float, required=True)
    c.add_argument("--material", default="4130"); c.add_argument("--apoyo", default="voladizo")
    e = sub.add_parser("columna")
    for k in ("D_mm", "t_mm", "L_mm", "carga_kN"):
        e.add_argument("--" + k, type=float, required=True)
    e.add_argument("--material", default="4130"); e.add_argument("--K", type=float, default=1.0)
    f = sub.add_parser("presion")
    for k in ("D_mm", "t_mm", "P_bar"):
        f.add_argument("--" + k, type=float, required=True)
    f.add_argument("--material", default="PET"); f.add_argument("--FS", type=float, default=4.0)
    t = sub.add_parser("tabla_pernos"); t.add_argument("clase", nargs="?", default="8.8")
    x = p.parse_args()

    if x.cmd == "perno":
        print(_fmt(perno(x.metrica, x.clase, x.K, x.carga_kN * 1e3 if x.carga_kN else None, x.corte)))
    elif x.cmd == "soldadura":
        print(_fmt(soldadura_filete(x.pierna_mm, x.largo_mm, x.carga_kN * 1e3)))
    elif x.cmd == "tubo":
        print(_fmt(tubo_flexion(x.D_mm, x.t_mm, x.L_mm, x.material, x.carga_N, x.apoyo)))
    elif x.cmd == "columna":
        print(_fmt(columna_euler(x.D_mm, x.t_mm, x.L_mm, x.material, x.carga_kN * 1e3, x.K)))
    elif x.cmd == "presion":
        print(_fmt(recipiente_presion(x.D_mm, x.t_mm, x.P_bar, x.material, x.FS)))
    elif x.cmd == "tabla_pernos":
        print(f"| Métrica | Clase {x.clase} | Precarga (kN) | Torque seco K=0,2 (N·m) | Torque lubricado K=0,15 (N·m) |")
        print("|---|---|---|---|---|")
        for m in ["M3", "M4", "M5", "M6", "M8", "M10", "M12", "M16", "M20"]:
            s, l = perno(m, x.clase, 0.2), perno(m, x.clase, 0.15)
            print(f"| {m} | | {s['precarga_kN']:.1f} | {s['torque_Nm']:.1f} | {l['torque_Nm']:.1f} |")


if __name__ == "__main__":
    main()

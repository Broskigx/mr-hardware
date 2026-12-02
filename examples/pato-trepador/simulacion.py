"""Pato trepador v3: optimizacion de succion (varias camaras/ventiladores) y resistencia a golpes."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.optimize import brentq
from scipy.integrate import solve_ivp

rho, g, Cd = 1.2, 9.81, 0.6
import os
OUT = os.path.dirname(os.path.abspath(__file__)) + "/"

# ---------------- ventiladores (datos de tienda) ----------------
def fan_from(thrust_g, d_in, d_hub):
    A = np.pi / 4 * (d_in**2 - d_hub**2)
    T = thrust_g / 1000 * g
    v = np.sqrt(T / (rho * A))
    return dict(Q0=v * A, P0=1.3 * 0.5 * rho * v**2, A=A)

EDF50 = fan_from(770, 0.0507, 0.026)                 # 3S 770 g
EDF40 = fan_from(650 * (11.1 / 14.8)**2, 0.040, 0.026)  # 4S 650 g -> 3S
ETA = 0.35

def fan_p(fan, Q, s):
    if s <= 0:
        return 0.0
    return max(fan["P0"] * s**2 * (1 - (Q / (fan["Q0"] * s))**2), 0.0)

# ---------------- modelo de camaras ----------------
# cada camara: area, perimetro exterior por lado con su hueco
def chamber_force(fan, s, cells, A_o=None):
    """cells: lista de (area, [ (largo, hueco), ... ]). A_o=None -> camara unica conectada directo."""
    def leak_coef(c):
        return sum(L * gap for L, gap in c[1])
    if A_o is None:  # todas las celdas comparten la misma presion
        K = sum(leak_coef(c) for c in cells)
        f = lambda P: fan_p(fan, Cd * K * np.sqrt(2 * P / rho), s) - P
        hi = fan["P0"] * s**2
        if hi < 1:
            return 0, 0, 0
        P = brentq(f, 1e-6, hi)
        Q = Cd * K * np.sqrt(2 * P / rho)
        return P * sum(c[0] for c in cells), Q, P
    # celdas aisladas por orificios A_o hacia un pleno
    def cell_dp(Pp, c):
        k = leak_coef(c)
        return Pp * A_o**2 / (A_o**2 + k**2)
    def flow(Pp):
        return sum(Cd * A_o * np.sqrt(2 * max(Pp - cell_dp(Pp, c), 0) / rho) for c in cells)
    f = lambda Pp: fan_p(fan, flow(Pp), s) - Pp
    hi = fan["P0"] * s**2
    if hi < 1:
        return 0, 0, 0
    Pp = brentq(f, 1e-6, hi)
    F = sum(cell_dp(Pp, c) * c[0] for c in cells)
    return F, flow(Pp), Pp

CRACK_L = 0.05
def grid_cells(W, H, nx, ny, gap, crack_gap=None):
    """divide W x H en nx*ny celdas; solo los bordes exteriores fugan. crack en la celda 0."""
    cw, ch = W / nx, H / ny
    cells = []
    for i in range(nx):
        for j in range(ny):
            edges = []
            if i == 0: edges.append(ch)
            if i == nx - 1: edges.append(ch)
            if j == 0: edges.append(cw)
            if j == ny - 1: edges.append(cw)
            segs = [(L, gap) for L in edges]
            if crack_gap and i == 0 and j == 0:      # grieta de 5 cm en un borde
                L0 = segs[0][0]
                cl = min(CRACK_L, L0)
                segs[0] = (L0 - cl, gap)
                segs.append((cl, crack_gap))
            cells.append((cw * ch, segs))
    return cells

# ---------------- variantes ----------------
comun = 76 + 19 + 6 + 6 + 16 + 8 + 1.7 + 15 + 8 + 15   # bateria, motores, ruedas, XIAO, camara, audio, IMU, cables, tornillos, parachoques
variantes = {
    "A: 1 EDF50, 1 camara":       dict(fans=[EDF50], W=.10, H=.12, n=(1, 1), iso=False, masa=comun + 77 + 36 + 106),
    "B: 1 EDF50, 4 ventosas":     dict(fans=[EDF50], W=.10, H=.12, n=(2, 2), iso=True,  masa=comun + 77 + 36 + 112),
    "C: 2 EDF40, 2 camaras":      dict(fans=[EDF40, EDF40], W=.10, H=.12, n=(1, 2), iso="fan", masa=comun + 2 * 40 + 2 * 36 + 116),
    "D: 1 EDF50, 4 ventosas XL":  dict(fans=[EDF50], W=.12, H=.14, n=(2, 2), iso=True,  masa=comun + 77 + 36 + 121),
}

def evaluar(v, s, gap, crack=None, techo=False, mu=0.6, fan_fail=False, A_o=None):
    m = v["masa"] / 1000
    W = m * g
    if v["iso"] == "fan":   # cada ventilador con su camara
        F, Pel = 0, 0
        for k_, fan in enumerate(v["fans"]):
            cells = grid_cells(v["W"], v["H"] / 2, 1, 1, gap, crack if k_ == 0 else None)
            if fan_fail and k_ == 0:
                continue
            Fi, Qi, Pi = chamber_force(fan, s, cells)
            F += Fi; Pel += Pi * Qi / ETA
    else:
        cells = grid_cells(v["W"], v["H"], *v["n"], gap, crack)
        if fan_fail:
            F, Pel = 0, 0
        else:
            F, Q, P = chamber_force(v["fans"][0], s, cells, A_o if v["iso"] else None)
            Pel = P * Q / ETA
    drag = 0.06 * F
    if techo:
        sf = mu * (F - W) / drag if F > W else 0
        sf = min(sf, F / W)
    else:
        sf = mu * F / (W + drag)
    Ptot = Pel + 5 * 1.1 / 0.85
    return dict(F=F, sf=sf, P=Ptot, run=0.85 * 9.435 / Ptot * 60)

# --- optimizar tamano de orificio para variantes con ventosas aisladas ---
def best_orifice(v):
    best = None
    for d in np.linspace(0.004, 0.06, 57):      # diametro del orificio
        A_o = np.pi / 4 * d**2
        s = design_throttle(v, A_o)
        if s is None:
            continue
        global CRACK_L
        CRACK_L = 0.07
        crack = evaluar(v, s, 0.0005, crack=0.10, A_o=A_o)["sf"]
        CRACK_L = 0.05
        run = evaluar(v, s, 0.0005, A_o=A_o)["run"]
        score = min(crack, 2.0) * 10 + run    # primero seguridad con grieta, luego autonomia
        if best is None or score > best[0]:
            best = (score, d, A_o, s)
    return best

def design_throttle(v, A_o=None):
    for s in np.linspace(0.1, 0.95, 171):
        if evaluar(v, s, 0.0005, A_o=A_o)["sf"] >= 2.0:
            return round(s + 0.03, 3)
    return None

resultados = {}
print("VARIANTES  (pared pintada, acelerador minimo para margen x2 + 3 %)\n")
for nombre, v in variantes.items():
    A_o = None
    if v["iso"] is True:
        _, d, A_o, s = best_orifice(v)
        v["orif"] = d
    else:
        s = design_throttle(v)
    r_ok = evaluar(v, s, 0.0005, A_o=A_o)
    r_mate = evaluar(v, s, 0.0010, A_o=A_o)
    r_crack = evaluar(v, s, 0.0005, crack=0.005, A_o=A_o)
    r_techo = evaluar(v, s, 0.0005, techo=True, A_o=A_o)
    CRACK_L = 0.07
    r_sev = evaluar(v, s, 0.0005, crack=0.10, A_o=A_o)
    CRACK_L = 0.05
    r_fail = evaluar(v, 1.0, 0.0005, fan_fail=True, A_o=A_o) if len(v["fans"]) > 1 else dict(sf=0)
    resultados[nombre] = dict(sev=r_sev, s=s, ok=r_ok, mate=r_mate, crack=r_crack, techo=r_techo, fail=r_fail, A_o=A_o)
    print(f"{nombre:28s} masa={v['masa']:.0f} g  acel={s*100:.0f}%  "
          + (f"orificio={v['orif']*1000:.0f} mm  " if 'orif' in v else "")
          + f"SF lisa={r_ok['sf']:.2f}  SF mate={r_mate['sf']:.2f}  SF grieta={r_crack['sf']:.2f}  "
          f"SF techo={r_techo['sf']:.2f}  SF esquina fuera={r_sev['sf']:.2f}  SF 1 ventilador muerto={r_fail['sf']:.2f}  "
          f"autonomia={r_ok['run']:.1f} min")

# ---------------- Monte Carlo del ganador ----------------
def monte_carlo(nombre, N=4000):
    v = variantes[nombre]; R = resultados[nombre]
    rng = np.random.default_rng(7)
    caidas, runs = 0, []
    base = v["masa"]
    for _ in range(N):
        v["masa"] = base * rng.uniform(0.9, 1.1)
        gap = 0.0005 * rng.uniform(0.6, 1.6)
        crack = 0.005 if rng.random() < 0.2 else None   # 20 % de las veces cruza una grieta/enchufe
        r = evaluar(v, R["s"], gap, crack=crack, mu=rng.uniform(0.45, 0.8), A_o=R["A_o"])
        runs.append(r["run"])
        caidas += r["sf"] < 1.0
    v["masa"] = base
    return caidas / N * 100, np.percentile(runs, 5), np.percentile(runs, 95)

print()
for n in variantes:
    c, p5, p95 = monte_carlo(n)
    resultados[n]["mc"] = (c, p5, p95)
    print(f"MC {n:28s} caidas={c:.1f} %  autonomia {p5:.1f}-{p95:.1f} min")

# ---------------- choque / caida ----------------
m_imp = variantes["D: 1 EDF50, 4 ventosas XL"]["masa"] / 1000
A_hit = 10e-4   # 10 cm2 de contacto (golpe de canto)
protecciones = {
    "Sin proteccion (carcasa PLA)": dict(t=0.001, sig=None, k=6e5),
    "TPU 95A macizo 6 mm":          dict(t=0.006, sig=None, k=26e6 * A_hit / 0.006),
    "Espuma EVA 15 mm":             dict(t=0.015, sig=0.12e6, ed=0.65),
    "Panal TPU 85A 15 mm":          dict(t=0.015, sig=0.35e6, ed=0.60),
    "Panal TPU 85A 20 mm":          dict(t=0.020, sig=0.35e6, ed=0.60),
    "Panal TPU 85A 20 mm (suave)":  dict(t=0.020, sig=0.20e6, ed=0.60),
}
def peak_g(p, h, m=m_imp):
    v0 = np.sqrt(2 * g * h)
    k_hard = 5e6
    def force(x, v):
        if x <= 0:
            return 0
        if p.get("sig") is None:
            Fs = p["k"] * x
        else:
            xd = p["ed"] * p["t"]
            Fs = p["sig"] * A_hit * min(1, x / 0.0005) + (k_hard * (x - xd) if x > xd else 0)
        return Fs + 2 * 0.15 * np.sqrt(5e5 * m) * v * (v > 0) * min(1, x / 0.002)
    def rhs(t, y):
        x, v = y
        return [v, g - force(x, v) / m]
    ev = lambda t, y: y[1]
    ev.terminal, ev.direction = True, -1
    sol = solve_ivp(rhs, [0, 0.1], [0, v0], max_step=2e-6, events=ev)
    F = [force(x, v) for x, v in zip(sol.y[0], sol.y[1])]
    return max(F) / m / g, max(sol.y[0]) * 1000

alturas = [0.5, 1.0, 1.5, 2.0]
print("\nCAIDAS (pico de aceleracion en g; <200 g = electronica y LiPo OK)")
choque = {}
for n, p in protecciones.items():
    vals = [peak_g(p, h) for h in alturas]
    choque[n] = vals
    print(f"{n:30s} " + "  ".join(f"{h} m: {G:5.0f} g ({x:4.1f} mm)" for h, (G, x) in zip(alturas, vals)))

# ---------------- graficos ----------------
fig, ax = plt.subplots(1, 2, figsize=(10, 4.2))
nombres = list(variantes)
xs = np.arange(len(nombres))
w = 0.25
ax[0].bar(xs - w, [resultados[n]["ok"]["sf"] for n in nombres], w, label="Pared lisa")
ax[0].bar(xs, [resultados[n]["sev"]["sf"] for n in nombres], w, label="Una esquina fuera de la pared")
ax[0].bar(xs + w, [resultados[n]["fail"]["sf"] for n in nombres], w, label="1 ventilador muerto")
ax[0].axhline(1, color="r", ls="--", lw=1); ax[0].text(-0.45, 1.05, "se cae bajo esta linea", fontsize=7, color="r")
ax[0].set_xticks(xs, [n.split(":")[0] for n in nombres]); ax[0].set_ylabel("Margen de agarre (x)")
ax[0].set_title("¿Se pega? (mas alto = mejor)"); ax[0].legend(fontsize=7)
ax2 = ax[0].twinx()
ax2.plot(xs, [resultados[n]["ok"]["run"] for n in nombres], "ko-", label="autonomia")
ax2.set_ylabel("Autonomia (min)"); ax2.set_ylim(0, 30)
for n, vals in choque.items():
    ax[1].plot(alturas, [v[0] for v in vals], "o-", label=n)
ax[1].axhline(200, color="r", ls="--", lw=1); ax[1].text(0.5, 210, "limite seguro 200 g", fontsize=7, color="r")
ax[1].set_yscale("log"); ax[1].set_xlabel("Altura de caida (m)"); ax[1].set_ylabel("Golpe (g)")
ax[1].set_title("Resistencia a golpes"); ax[1].legend(fontsize=7)
for a in ax: a.grid(alpha=.3)
fig.tight_layout()
fig.savefig(OUT + "simulacion_pato_v3.png", dpi=150)

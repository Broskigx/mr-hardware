# Dominios: aéreo (drones y aviones RC) y energía / alto voltaje

## Aéreo
- Empuje/peso ≥ 2 en multirrotores (≥ 3-4 para acrobacia); ≥ 0,5-0,7 en ala
  fija con despegue a mano.
- Autonomía: teoría de momento en el vuelo estacionario (ver
  `scripts/sim_kit.py`), con eficiencia total de 0,4-0,6.
- Estructura: carbono en brazos; vibraciones aisladas en la controladora.
- Normativa: registro, peso máximo sin licencia, zonas prohibidas y altura
  máxima según la autoridad aeronáutica del país (el agente de seguridad lo busca).
- Seguridad: failsafe (aterrizar o volver al perder la señal), protectores de hélice
  cerca de personas y alarma de batería.

## Energía y alto voltaje (packs, solares, inversores)
- Por encima de ~60 V CC: tratar como alto voltaje (aislamiento, IP, herramientas aisladas).
- Pack: celdas del mismo lote; configuración S×P calculada por voltaje,
  energía y corriente; soldadura por puntos de níquel (no estaño sobre las
  celdas); BMS con balanceo; fusible por grupo o pack.
- Térmica: calor = I² × R interna; refrigeración por aire o líquido según W/kg.
- Solar: dimensiona paneles, regulador MPPT y batería por el peor mes de
  radiación del lugar; protección contra rayos y tierra.
- Cableado: calibre por corriente, largo (caída <3 %) y temperatura; borneras
  y terminales con crimpado correcto.

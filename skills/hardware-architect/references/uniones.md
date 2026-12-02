# Uniones: pernos, soldadura, adhesivos y compuestos

## Pernos métricos (ISO 898-1)

| Clase | Resistencia de prueba (MPa) | Rotura (MPa) | Uso |
|---|---|---|---|
| 8.8 | 580 (≤M16) | 800 | General: chasis, soportes |
| 10.9 | 830 | 1040 | Muy cargados: suspensión, motores, ruedas |
| 12.9 | 970 | 1220 | Máxima carga, no galvanizar (fragilización) |
| A2-70 / A4-70 (inox) | ~450 | 700 | Corrosión; menos resistente que 8.8 |

Área resistente (mm²): M3 5,03 · M4 8,78 · M5 14,2 · M6 20,1 · M8 36,6 ·
M10 58,0 · M12 84,3 · M16 157 · M20 245.

**Torque de apriete:** precarga F = 0,75 × resistencia de prueba × área;
torque T ≈ K × F × d, con K ≈ 0,20 en seco y ≈ 0,15 lubricado.
`scripts/estructura.py perno` lo calcula. Valores de referencia (seco,
K=0,2, 8.8): M5 6 N·m · M6 10 · M8 25 · M10 50 · M12 85.

**Reglas:**
- Rosca enganchada ≥ 1×d en acero, ≥ 2×d en aluminio o un inserto
  (Helicoil o roscado) si se desmonta seguido.
- Vibración: tuerca autoblocante de metal o nylon, o fijador de rosca de
  fuerza media (azul). Las piezas críticas de seguridad (dirección, frenos,
  suspensión) van con tuerca y pasador o tuerca autoblocante + marca de
  torque.
- Los pernos trabajan mejor a tracción (precarga) que a corte; en uniones a
  corte usa pernos con caña lisa en el plano de corte.
- En aluminio o compuesto, usa arandelas anchas para no aplastar.

## Soldadura

| Proceso | Para | Ventaja | Cuidado |
|---|---|---|---|
| MIG/MAG (GMAW) | Acero | Rápido y fácil de aprender | Salpicadura; viento |
| TIG (GTAW) | Acero, inox, cromoly, aluminio (con CA) | Calidad y control | Lento; requiere práctica |
| Electrodo (SMAW) | Acero estructural en exterior | Equipo barato | Escoria, aspecto |
| Por puntos | Chapa fina | Carrocerías | Equipo especial |

**Filete:** garganta a = 0,707 × pierna. Resistencia admisible al corte
(electrodo E70xx o ER70S-6, AISC): 0,30 × 482 MPa ≈ 145 MPa sobre el área
de garganta × largo. `scripts/estructura.py soldadura` lo calcula.

**Reglas:**
- Cromoly 4130: TIG con aporte ER70S-2 (o ER80S-D2); evita enfriar de golpe.
- Aluminio 6061: aporte 4043 o 5356; la zona afectada por el calor pierde
  ~40-60 % de resistencia; refuerza con cartelas o vuelve a tratar
  térmicamente si es crítico.
- No sueldes en zonas de máxima flexión; lleva las soldaduras a zonas de
  baja carga o pon cartelas (gussets).
- Inspección: visual siempre; líquidos penetrantes en uniones críticas.

## Adhesivos estructurales
- Epoxi bicomponente (por ejemplo, 3M DP460): metal, compuesto; corte ~25-30 MPa.
- Metacrilato (por ejemplo, Plexus MA300): aluminio y plásticos; tolera
  superficies menos preparadas.
- Cianoacrilato: piezas pequeñas, no estructural.
- Preparación: desengrasar, lijar (grano 80-120) y limpiar de nuevo. El área
  de pegado manda: diseña uniones a corte, nunca a pelado.

## Compuestos (fibra de carbono / vidrio)
- Laminado: define capas y orientación (por ejemplo [0/±45/90]s), gramaje
  (200-400 g/m² para tejido) y resina epoxi.
- Métodos: manual + vacío (casero, ~40 % de fibra), infusión (~55 %),
  preimpregnado con autoclave (~60 %+, industrial).
- Pernos: insertos de aluminio o acero pegados, con refuerzo local de capas.
- Uniones compuesto-metal: pegado + pernos (híbrida); cuida la corrosión
  galvánica carbono-aluminio aislando con una capa de fibra de vidrio.

## Remaches
- Remache ciego (pop) de aluminio o acero en chapa fina y carrocerías.
- Remache estructural (Huck, Monobolt) en chasis de aluminio y remolques.

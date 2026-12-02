# Dominio: vehículos (de kart a auto de tamaño real)

## Cómo se aborda un auto real
Un auto es un sistema de sistemas. Descomponlo y pasa cada subsistema por el
equipo, en este orden de dependencia:

1. Requisitos: plazas, autonomía (km), velocidad máxima, 0-100 km/h, masa
   objetivo, presupuesto, uso (ciudad, carretera, pista) y país (legalidad).
2. Tren motriz y batería (EV): `scripts/vehiculo_ev.py` calcula energía para
   X km, tamaño del pack, potencia, par y aceleración.
3. Chasis y estructura de seguridad: tipo (escalera, tubular espacial,
   monocasco de compuesto o plataforma de donante), rigidez torsional
   objetivo y zonas de deformación.
4. Suspensión y dirección: geometría (doble trapecio, McPherson), recorridos,
   centro de balanceo, Ackermann, resortes y amortiguadores.
5. Frenos: discos y pinzas dimensionados para detener la masa total desde la
   velocidad máxima repetidas veces; freno regenerativo + hidráulico de
   doble circuito.
6. Alto voltaje: pack, BMS, contactores, precarga, fusible principal,
   desconexión de servicio, monitor de aislamiento, cargador a bordo y
   conector (CCS2, Tipo 2, etc.).
7. Bajo voltaje (12 V), luces, instrumentos, control del vehículo (VCU) y CAN.
8. Carrocería: aerodinámica (Cd·A), materiales (fibra de vidrio, carbono,
   aluminio) y fijaciones.
9. Homologación y legalidad (agente seguridad-normativa).

## Atajo realista: plataforma donante
Construir desde cero un auto legal para la calle es un proyecto de años. Para
llegar a la calle antes, el camino más corto suele ser:
- Conversión EV de un auto existente ya homologado (se conservan el chasis,
  la suspensión, los frenos y el certificado): kits y motores de EV
  desarmados (Tesla, Nissan Leaf, Hyundai) o kits comerciales.
- Kit car con chasis certificado + tren motriz eléctrico.
- Chasis propio solo para uso en pista o circuito privado, mientras se tramita.
Presenta siempre las 3 rutas con tiempo, costo y legalidad, y recomienda una.

## Números de referencia (EV compacto, verificar con el simulador)
- Consumo: ~130-180 Wh/km en carretera según masa, Cd·A y velocidad.
- 400 km reales ≈ 55-75 kWh utilizables; pack de ~350-500 kg con celdas
  actuales.
- Celdas comunes: 21700 (~5 Ah), prismáticas LFP o NMC, módulos de EV desarmados.
- Voltaje de pack típico: 350-400 V (96S-108S NMC) u 800 V.

## Seguridad no negociable en vehículos
- Jaula o estructura antivuelco calculada si es de construcción propia.
- Frenos de doble circuito y freno de estacionamiento mecánico.
- Cinturones de 3 puntos anclados a la estructura calculada.
- Alto voltaje aislado, con interlock y corte por choque (sensor inercial).
- Pruebas progresivas: banco → recinto cerrado a baja velocidad → pista.
- Factores de carga de diseño típicos: vertical 3 g, frenado 1,5 g,
  lateral 1,5 g (combinar), y bache o impacto de rueda 4-5 g en suspensión.

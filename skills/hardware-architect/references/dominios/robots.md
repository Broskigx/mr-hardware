# Dominio: robots (de escritorio a robots reales y potentes)

## Escalas
- **S (escritorio, <2 kg):** servos de hobby, microcontrolador, PLA/PETG.
- **M (1-20 kg):** motores DC/BLDC con reductora, aluminio y PETG-CF, 12-24 V.
- **L (20-150 kg; brazos, cuadrúpedos, móviles de carga):** actuadores
  cuasi-directos (BLDC + reductora planetaria 6:1 a 10:1) o cicloidal/armónica,
  drivers FOC (ODrive, moteus, VESC), aluminio 6061 mecanizado, acero en ejes,
  24-48 V.
- **XL (humanoides o máquinas industriales):** actuadores comerciales,
  estructuras de aluminio y acero, normas de seguridad de maquinaria.

## Dimensionado de actuadores
1. Par por articulación = peso del eslabón y de la carga × brazo de palanca
   en la peor postura × aceleración (×1,5-2 para dinámica) × FS.
2. Elige motor + reductora con par continuo ≥ par de régimen y par pico ≥
   par máximo. Revisa la temperatura (corriente RMS en el ciclo).
3. Rodamientos y ejes calculados (agente ingeniero-estructural): cargas
   radiales, axiales y de momento.
4. Encoders: absolutos en las articulaciones para no tener que buscar el cero.

## Potencia
- Batería con descarga continua ≥ 1,5 × la suma de corrientes de régimen.
- Bus de energía con fusible por rama, contactor principal y precarga si el
  bus pasa de ~24 V con condensadores grandes.

## Control
- FOC para BLDC; control en cascada (corriente → velocidad → posición).
- ROS 2 para robots con computadora; microcontrolador para lazos rápidos.

## Seguridad no negociable (robots que pueden herir)
- Parada de emergencia cableada que corta la energía de los motores (no
  solo el software), visible y al alcance.
- Límite de par y velocidad, detección de colisión por corriente y
  watchdog de comunicación.
- Freno mecánico en ejes con carga por gravedad.
- Pruebas con el robot sujeto o en zona delimitada antes de operar cerca de
  personas.
- Nada de robots armados ni diseñados para golpear o herir a personas.

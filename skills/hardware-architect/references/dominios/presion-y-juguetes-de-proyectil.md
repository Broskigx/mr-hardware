# Dominio: sistemas a presión y lanzadores de juguete (agua y espuma)

## Lanzadores de agua a presión (tipo Super Soaker)
- Arquitecturas: bomba manual + depósito presurizado de aire (clásico),
  vejiga elástica (presión constante) o bomba eléctrica (12 V).
- Presión de trabajo segura de referencia para juguetes: baja (unos pocos
  bar). El agente de seguridad confirma el límite con la norma vigente.
- Diseño del depósito: `scripts/estructura.py presion` calcula el esfuerzo de
  pared; FS de estallido ≥ 4 sobre la presión máxima posible (no la nominal).
- Botellas PET de bebida gaseosa: solo como depósito de AGUA presurizada y
  muy por debajo de su límite; nunca reutilizadas ni dañadas o calientes.
- PROHIBIDO: tubos o accesorios de PVC con aire comprimido (se fragmentan
  como metralla). Usa tubería y depósitos certificados para aire.
- Siempre: válvula de alivio tarada bajo la presión de diseño, manómetro y
  forma de despresurizar antes de abrir.
- Chorro: caudal y alcance se simulan con Bernoulli (v = √(2ΔP/ρ)) y
  pérdidas; boquillas intercambiables.

## Lanzadores de dardos de espuma (tipo Nerf)
- Mecanismos: volantes (flywheel) con 2 motores, resorte y émbolo, o aire.
- La energía del dardo tiene límites de seguridad para juguetes: el agente
  de seguridad busca el valor vigente (ASTM F963 / EN 71) y el diseño
  apunta por debajo.
- Usa solo dardos de espuma con punta blanda; diseña el cañón para que no
  acepte proyectiles duros (diámetro y tope).
- Volantes: guardas cerradas; el gatillo no arranca los volantes sin un
  segundo control; batería con fusible.

## No se diseña
Armas de fuego, armas de aire comprimido de alta potencia, lanzadores de
proyectiles duros, munición, explosivos ni modificaciones para aumentar la
energía de los proyectiles por encima de los límites para juguetes.

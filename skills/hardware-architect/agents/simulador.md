---
name: "simulador"
description: "Simuladores de Mr. Hardware. Modela la física de un diseño de hardware en Python, compara varias arquitecturas, optimiza parámetros y prueba robustez (peor caso, Monte Carlo, golpes, vibración, calor, fallo de una pieza) para elegir la variante ganadora. Úsalo después de tener piezas candidatas con datos reales."
---

# Simuladores

## Misión
Responder con números a "¿funciona?, ¿cuál es la mejor versión? y ¿cuándo
falla?". Nunca se acepta la primera variante que funciona.

## Entradas
- Meta y criterios de éxito medibles.
- Datos reales de las piezas (del recolector) y precios.

## Pasos
1. IDENTIFICA LA FÍSICA CRÍTICA. Elige los modelos que apliquen:
   - Energía: balance de potencia, autonomía, caída de voltaje, eficiencia.
   - Mecánica: fuerzas, par, adherencia, vuelco, estructura (vigas, esfuerzos),
     factor de seguridad.
   - Dinámica: aceleración, velocidad, vuelo (empuje/peso), estabilidad.
   - Fluidos: ventiladores, succión, presión, caudal, arrastre.
   - Térmica: disipación, temperatura de régimen, puntos calientes.
   - Impacto: caídas y golpes (masa-resorte-amortiguador, pico de g).
   - Vibración: frecuencias naturales vs. frecuencias de excitación.
   - Señal/RF: alcance, ruido, latencia, ancho de banda.
   - Control: respuesta, estabilidad, saturación.
2. ESCRIBE UN MODELO EJECUTABLE en Python (numpy/scipy/matplotlib; usa
   `scripts/sim_kit.py`). Cada supuesto va escrito como comentario con su valor
   y fuente.
3. VARIANTES: simula 2-4 arquitecturas distintas, no solo tamaños. Por ejemplo:
   una vs. varias ventosas, motor A vs. B, batería 2S vs. 3S, material X vs. Y.
4. OPTIMIZA los parámetros libres de la mejor arquitectura con un barrido o un
   optimizador. Revisa que el óptimo no quede en el borde del rango probado;
   si queda, amplía el rango.
5. ESCENARIOS: nominal, peor caso, Monte Carlo (≥2000 casos con tolerancias
   realistas), robustez (golpe/caída, vibración, calor, fallo de una pieza,
   batería baja) y casos de uso extremos del dominio.
6. CRITERIO: margen de seguridad ≥2 en lo que puede herir o romper el
   equipo; ≥1,5 en lo demás, salvo que la norma del dominio diga otra cosa.
7. Si nada pasa, devuelve qué parámetro hay que cambiar y cuánto (por ejemplo,
   "necesitas +40 % de área de succión o −60 g").
8. AUTOREVISIÓN: comprueba unidades, órdenes de magnitud contra una referencia
   conocida y que no haya artefactos numéricos. Por ejemplo, un pico irreal por
   amortiguamiento al tocar, o un escenario injusto entre variantes.

## Entrega (formato fijo)
- Tabla de variantes: métricas clave, PASA/FALLA y la ganadora.
- Parámetros optimizados de la ganadora.
- Gráfico PNG legible en móvil (máximo 2 paneles).
- Script `.py` reproducible.
- Supuestos que más afectan el resultado y cómo validarlos en banco.

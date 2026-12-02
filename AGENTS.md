# Mr. Hardware: instrucciones para agentes de código

Este repositorio contiene una skill de diseño de hardware.

- Cuando el usuario pida diseñar, especificar, presupuestar, validar o escalar a
  producción un dispositivo físico, lee y sigue
  `skills/hardware-architect/SKILL.md` al pie de la letra.
- Los manuales de cada especialista están en `skills/hardware-architect/agents/`.
  Si tu entorno permite lanzar subagentes, lanza uno por manual; si no, ejecuta
  cada rol tú mismo en el orden del pipeline.
- Las herramientas están en `skills/hardware-architect/scripts/` (Python 3 con
  numpy, scipy y matplotlib; Graphviz es opcional).
- Ejemplo completo de referencia: `examples/pato-trepador/`.

# 🔧 Mr. Hardware

**De la idea al plan de construcción real: gadgets, robots potentes, lanzadores de agua o un auto eléctrico de tamaño real. 10 agentes IA buscan piezas reales, simulan, calculan la estructura (materiales, pernos, soldadura, fibra de carbono), revisan conexiones y seguridad, escriben el firmware y te entregan todo listo para fabricar.**

*From idea to a real build plan — gadgets, powerful robots, water blasters or a full-size EV. 10 AI agents source real parts, simulate, do the structural engineering, check wiring and safety, write firmware and hand you a build-ready plan. English below.*

```
Tú: "Auto eléctrico de tamaño real, seguro, rápido y con 400 km de autonomía"
Mr. Hardware: lo divide en subsistemas → calcula batería (~60 kWh útiles), motor y chasis →
              compara 3 rutas (conversión, kit car, desde cero) con costo, tiempo y legalidad →
              piezas, pernos y torques, soldaduras, protecciones de alto voltaje, homologación,
              y lo entrega por fases.
```

## Qué hace

| Agente | Rol |
|---|---|
| 🔎 **Recolector de materiales** | Piezas reales con datasheet y tienda: nada inventado |
| 💲 **Precios** | Precio actual, tienda, alternativas baratas |
| 🧪 **Simuladores** | Física en Python: variantes, optimización, peor caso, Monte Carlo, golpes, fatiga, calor |
| 🏗️ **Ingeniero estructural** | Acero, cromoly, aluminio, titanio, fibra de carbono; pernos con clase y torque, soldaduras, laminados, tolerancias |
| 🔌 **Comprobador de conexiones** | Voltajes, corrientes, pines, calibres, conectores, roscas |
| 🛡️ **Seguridad y normativa** | FMEA, protecciones por diseño (parada de emergencia, alivio de presión, alto voltaje), normas y homologación |
| 💻 **Firmware** | Código de control con PID, watchdog y encendido seguro |
| 👁️ **Vista** | Diagrama de conexiones (PNG/SVG), vista 3D y explosionada |
| ✅ **Comprobador de calidad** | Audita todo y devuelve el trabajo si algo falla |
| 🏭 **Escalar a real** | PCB propia, fabricación en serie, certificaciones y costos a 1.000 y 10.000 unidades |

**Regla suprema:** nada es demasiado complejo. Los proyectos grandes (escala L y XL) se descomponen en subsistemas, cada uno pasa por el equipo, todo se integra y se vuelve a simular, y se entrega por fases. Si construirlo desde cero no es realista, también te da el atajo que lo hace realidad antes.

**Lo que recibes:** resumen con costo y tiempo, habilidades y herramientas necesarias, por qué ganó ese diseño (con gráfico), lista de materiales con tornillería, perfiles y consumibles, precios con tienda, tabla de uniones y torques, diagrama de conexiones, vistas 3D, armado paso a paso con pruebas, firmware, encendido seguro, y seguridad y legalidad.

## Instalación

### Claude.ai (web o app)
1. Descarga `hardware-architect.zip` desde [Releases](https://github.com/Broskigx/mr-hardware/releases).
2. Activa la ejecución de código en la configuración (Capabilities).
3. En Customize → Skills, sube el ZIP.

### Claude Code (plugin, recomendado)
```
/plugin marketplace add Broskigx/mr-hardware
/plugin install mr-hardware@mr-hardware
```
Así se instalan la skill y los 10 agentes como subagentes reales (`mr-hardware:simulador`, etc.).

### Claude Code (manual)
```bash
git clone https://github.com/Broskigx/mr-hardware
cp -r mr-hardware/skills/hardware-architect ~/.claude/skills/
cp mr-hardware/agents/*.md ~/.claude/agents/
```

### Otros agentes (Codex, Cursor, Gemini CLI…)
Copia la carpeta `skills/hardware-architect/`. El archivo [`AGENTS.md`](AGENTS.md) le indica al agente cómo usarla. Si no tiene subagentes, el orquestador ejecuta cada rol él mismo, en orden.

### Requisitos para las simulaciones
```bash
pip install -r requirements.txt   # numpy, scipy, matplotlib
# opcional, para los diagramas: Graphviz (apt install graphviz / brew install graphviz)
```

## Uso
```
/hardware-architect brazo robótico de 6 ejes que levante 5 kg
/hardware-architect lanzador de agua a presión, seguro, con 12 m de alcance
/hardware-architect auto eléctrico de 2 plazas con 400 km de autonomía
```

## Estructura
```
.claude-plugin/          plugin.json + marketplace.json (Claude Code)
agents/                  los 10 agentes como subagentes de Claude Code
skills/hardware-architect/
  SKILL.md               orquestador (Mr. Hardware)
  agents/                manuales de cada agente (los usa la skill en cualquier entorno)
  references/            materiales, uniones (pernos, soldadura, compuestos) y dominios
  scripts/               sim_kit · estructura · vehiculo_ev · diagrama · bom · vista3d
tests/ejemplo/           datos mínimos para probar los scripts
```

## Herramientas incluidas
```bash
python scripts/estructura.py tabla_pernos 10.9                      # torques de apriete
python scripts/estructura.py soldadura --pierna_mm 5 --largo_mm 80 --carga_kN 20
python scripts/estructura.py presion --D_mm 90 --t_mm 0.35 --P_bar 2 # recipiente a presión
python scripts/vehiculo_ev.py --autonomia_km 400                     # batería, motor y consumo de un EV
python scripts/diagrama.py conexiones.json salida                    # diagrama PNG + SVG
python scripts/bom.py bom.csv                                        # lista + precios + total
python scripts/vista3d.py vista.json salida                          # vistas 3D + .obj
python scripts/sim_kit.py                                            # variantes + Monte Carlo
```

## ⚠️ Límites
Diseña vehículos, robots potentes, maquinaria, alto voltaje y lanzadores de agua y de espuma tipo juguete, siempre con sus protecciones. **No** diseña armas de fuego, munición, explosivos, lanzadores de proyectiles duros, robots armados ni dispositivos para herir o espiar a personas. Las simulaciones son modelos de ingeniería: valida siempre en banco antes de confiarles tu seguridad o tu dinero.

---

## English

**Mr. Hardware** turns any hardware idea — from a gadget to a powerful robot or a full-size electric car — into an optimized, build-ready plan through a 10-agent pipeline: *Materials · Pricing · Simulators · Structural Engineer · Connections · Safety & Compliance · Firmware · View · Quality · Scale to Production*. Nothing is too complex: large systems are decomposed into subsystems, simulated, integrated and delivered in phases, with fasteners and torques, welds, composite layups, safety interlocks and regulatory paths. Replies in the user's language.

Install it on Claude.ai (upload `hardware-architect.zip` from Releases), as a Claude Code plugin (`/plugin marketplace add Broskigx/mr-hardware`), or manually in any agent that reads markdown skills (see `AGENTS.md`).

## Licencia
MIT © 2026 Broskigx

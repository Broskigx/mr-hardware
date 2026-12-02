# 🔧 Mr. Hardware

**Diseña cualquier hardware, del llavero al vehículo, con un equipo de 7 agentes IA que buscan piezas reales, simulan, comprueban y te entregan todo listo para armar.**

*Design any hardware with a team of 7 AI agents that source real parts, simulate, verify and hand you a build-ready design. English below.*

```
Tú: "Pato RC con cámara 4K que se pega en las paredes y hace Cuak"
Mr. Hardware: simula 4 variantes → elige la de 4 ventosas → 17 min de autonomía,
              aguanta caídas de 1,2 m → lista de piezas, precios ($312),
              diagrama de conexiones, vista 3D y armado paso a paso.
```

## Qué hace

| Agente | Rol |
|---|---|
| 🔎 **Recolector de materiales** | Busca piezas reales con datasheet: nada inventado |
| 💲 **Precios** | Precio actual, tienda, alternativas baratas |
| 🧪 **Simuladores** | Física en Python: variantes, optimización, peor caso, Monte Carlo, golpes, calor |
| 🔌 **Comprobador de conexiones** | Voltajes, corrientes, pines, calibres, conectores, roscas |
| 👁️ **Vista** | Diagrama de conexiones (PNG/SVG), vista 3D y explosionada |
| ✅ **Comprobador de calidad** | Audita todo y devuelve el trabajo si algo falla |
| 🏭 **Escalar a real** | PCB propia, fabricación, certificaciones y costos a 1.000 y 10.000 unidades |

**Regla suprema:** ningún proyecto es demasiado complejo. Los proyectos grandes se descomponen en subsistemas, cada uno pasa por el equipo y al final todo se integra y se vuelve a simular.

**Lo que recibes:** resumen, por qué ganó ese diseño (con gráfico), lista de materiales con tornillería y cables, precios, diagrama de conexiones, armado paso a paso con pruebas y cuidados. Los planos 3D se piden aparte.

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
Así se instalan la skill y los 7 agentes como subagentes reales (`mr-hardware:simulador`, etc.).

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
/hardware-architect brazo robótico de 4 ejes que levante 500 g, menos de 150 USD
```
o simplemente: *"diséñame un dron de reparto que aguante lluvia"*.

## Estructura
```
.claude-plugin/        plugin.json + marketplace.json (Claude Code)
agents/                los 7 agentes como subagentes de Claude Code
skills/hardware-architect/
  SKILL.md             orquestador (Mr. Hardware)
  agents/              manuales de cada agente (los usa la skill en cualquier entorno)
  scripts/             diagrama.py · bom.py · sim_kit.py · vista3d.py
examples/pato-trepador/  ejemplo completo: simulación, BOM, diagrama y vista 3D
```

## Herramientas incluidas
```bash
python scripts/diagrama.py conexiones.json salida   # diagrama PNG + SVG
python scripts/bom.py bom.csv                       # lista simple + precios + total
python scripts/vista3d.py vista.json salida         # vista isométrica, explosionada y .obj
python scripts/sim_kit.py                           # demo: comparar variantes + Monte Carlo
```

## ⚠️ Límites
No diseña armas ni dispositivos para dañar o espiar a personas. Las simulaciones son modelos de ingeniería: valida siempre en banco antes de confiar tu seguridad o dinero en ellas.

---

## English

**Mr. Hardware** turns any hardware idea into an optimized, build-ready design through a 7-agent pipeline: *Materials Collector → Pricing → Simulators → Connections Checker → View → Quality Checker → Scale to Production*. It never refuses a project for being too complex: big systems are decomposed into subsystems, simulated, integrated and re-verified. Replies in the user's language.

Install it on Claude.ai (upload `hardware-architect.zip` from Releases), as a Claude Code plugin (`/plugin marketplace add Broskigx/mr-hardware`), or manually in any agent that reads markdown skills (see `AGENTS.md`).

## Licencia
MIT © 2026 Broskigx

# Materiales: guía rápida de Mr. Hardware

Valores típicos a temperatura ambiente, para predimensionar. Para el diseño
final, confirma con la ficha del proveedor real ([VERIFICAR] si no se pudo).

## Metales

| Material | Densidad (kg/m³) | E (GPa) | Fluencia (MPa) | Rotura (MPa) | Soldable | Uso típico |
|---|---|---|---|---|---|---|
| Acero S235 / A36 | 7850 | 200 | 235-250 | 360-400 | Muy fácil | Bastidores baratos, soportes |
| Acero S355 | 7850 | 210 | 355 | 470-630 | Fácil | Estructuras, chasis de escalera |
| Acero 4130 (cromoly), normalizado | 7850 | 205 | ~435 | ~670 | TIG, cuidado con el calor | Jaulas antivuelco, chasis tubulares, bicicletas |
| Acero inox 304 | 8000 | 193 | ~215 | ~505 | Sí | Corrosión, alimentos, agua |
| Aluminio 6061-T6 | 2700 | 69 | 276 | 310 | TIG/MIG; la zona soldada baja a ~110-140 MPa | Chasis, placas, perfiles |
| Aluminio 6082-T6 | 2700 | 70 | ~260 | ~310 | Igual que 6061 | Perfiles europeos |
| Aluminio 7075-T6 | 2810 | 72 | ~500 | ~570 | NO soldar | Piezas mecanizadas muy cargadas |
| Titanio Ti-6Al-4V | 4430 | 114 | ~880 | ~950 | Solo con gas protector completo | Aeroespacial, piezas premium |

## Compuestos (laminado curado)

| Material | Densidad (kg/m³) | E (GPa) | Resistencia (MPa) | Notas |
|---|---|---|---|---|
| Fibra de carbono UD (0°, dirección de la fibra) | ~1550 | ~135 | ~1500 tracción / ~1200 compresión | Altísima en una sola dirección |
| Carbono tejido 0/90 | ~1550 | ~70 | ~600 | Paneles, carcasas |
| Carbono cuasi-isótropo [0/±45/90]s | ~1550 | ~50 | ~500 | Placas que cargan en todas las direcciones |
| Fibra de vidrio tejida (epoxi) | ~1900 | ~20-25 | ~300 | Barata, aislante eléctrico |
| Sándwich carbono + núcleo de espuma o nido de abeja | Muy baja | Rigidez a flexión enorme | — | Pisos, paneles, monocascos |

Reglas: los pernos en compuesto van con insertos metálicos pegados; los
bordes se sellan; el compuesto es débil entre capas (delaminación) y frágil
al impacto.

## Plásticos (impresión 3D y mecanizado)

| Material | Fluencia aprox. (MPa) | Temperatura máx. de uso (°C) | Uso |
|---|---|---|---|
| PLA | 50-60 | ~55 | Prototipos, carcasas sin calor |
| PETG | ~50 | ~70 | Piezas funcionales, exteriores |
| ABS / ASA | ~40 | ~85-95 | Carcasas, sol (ASA) |
| Nylon PA12 / PA-CF | 45-90 | ~100+ | Engranajes, piezas que trabajan |
| Policarbonato | ~60 | ~115 | Resistencia al impacto, ventanas |
| TPU 85-95A | Flexible | ~80 | Parachoques, ruedas, juntas |
| POM (Delrin) | ~65 | ~100 | Bujes, engranajes mecanizados |
| UHMW-PE | ~20 | ~80 | Deslizaderas, bajo roce |

Las piezas impresas son anisótropas: entre capas resisten un 30-60 % menos.
Oriéntalas para que la carga vaya a lo largo de las capas.

## Cómo elegir
1. Rigidez por peso: E/ρ (carbono UD >> aluminio ≈ acero ≈ titanio).
2. Resistencia por peso: σ/ρ (carbono, titanio y 7075 ganan).
3. Si hay que soldar en el taller del usuario: acero (MIG) es lo más fácil;
   el aluminio necesita TIG de corriente alterna y experiencia.
4. Costo y disponibilidad local mandan en prototipos únicos.

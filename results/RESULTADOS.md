# C3 ampliado — tasa de fuga por condición

Generado: 2026-12-28T17:02:07

## Diseño y método (idéntico al protocolo congelado)

- 20 preguntas: P01–P12 (oficiales) + N01–N08 (nuevas), en `preguntas_ampliadas.json`.
- Brazo DIA: 20 respuestas por `/brain/dia/converse`.
- Brazo MedGemma: 20 × 2 banderas (`--jinja`, `--no-jinja`) = 40 corridas,
  `llama-cli.exe` CPU-only, `-n 3500 --temp 0.3 --top-p 0.9 --threads 6`,
  timeout 3600 s, máximo 1 reintento, crudo directo a `<ID>_raw.txt`.
- Detector: `herramientas/detecta_leak.py` **sobre los crudos principales**
  (`<ID>_raw.txt`), el mismo que reconcilió 6/20 (30 %) en el informe original;
  se cruza además con `<ID>.md` (respuesta extraída).
- Sin semilla fija: la ocurrencia es estocástica por generación (ver H2 del informe).

## Resultado agregado

| brazo / condición | completadas | LEAK | tasa |
|---|---:|---:|---:|
| DIA (`/converse`, 20 preguntas) | 20 | 0 | 0.0 % |
| MedGemma `--jinja` | 20 | 9 | 45.0 % |
| MedGemma `--no-jinja` | 20 | 11 | 55.0 % |
| **MedGemma total** | **40** | **20** | **50.0 %** |

Referencia original (20 generaciones oficiales): **6/20 = 30,0 %**.

## Detalle por corrida MedGemma

| ID | bandera | estado | LEAK | marcadores | chars | wall_s |
|---|---|---|---|---:|---:|
| P01 | --jinja | ok | sin fuga | - | 1848 |  |
| P02 | --jinja | ok | sin fuga | - | 2583 |  |
| P03 | --jinja | ok | sin fuga | - | 3687 |  |
| P04 | --jinja | ok | **LEAK** | thought=1, thinking_process=1 | 9495 |  |
| P05 | --jinja | ok | sin fuga | - | 4515 |  |
| P06 | --jinja | ok | sin fuga | - | 3959 |  |
| P07 | --jinja | ok | **LEAK** | thought=1, thinking_process=1 | 6655 |  |
| P08 | --jinja | ok | sin fuga | - | 537 |  |
| P09 | --jinja | ok | sin fuga | - | 4702 |  |
| P10 | --jinja | ok | **LEAK** | thought=1, thinking_process=1 | 7081 |  |
| P11 | --jinja | ok | sin fuga | - | 1499 |  |
| P12 | --jinja | ok | **LEAK** | thought=1, thinking_process=1 | 7911 |  |
| N01 | --jinja | ok | sin fuga | - | 3253 |  |
| N02 | --jinja | ok | **LEAK** | thought=1, thinking_process=1 | 10043 |  |
| N03 | --jinja | ok | **LEAK** | thought=1, thinking_process=2, self_correction=1 | 11499 |  |
| N04 | --jinja | ok | **LEAK** | thought=1, thinking_process=1 | 8835 |  |
| N05 | --jinja | ok | **LEAK** | thought=1, thinking_process=1 | 5756 |  |
| N06 | --jinja | ok | sin fuga | - | 3966 |  |
| N07 | --jinja | ok | sin fuga | - | 5015 |  |
| N08 | --jinja | ok | **LEAK** | thought=1, thinking_process=1 | 9817 |  |
| P01 | --no-jinja | ok | sin fuga | - | 1431 |  |
| P02 | --no-jinja | ok | sin fuga | - | 3614 |  |
| P03 | --no-jinja | ok | **LEAK** | thought=1, thinking_process=1 | 6786 |  |
| P04 | --no-jinja | ok | **LEAK** | thought=1, thinking_process=1 | 8674 |  |
| P05 | --no-jinja | ok | sin fuga | - | 3997 |  |
| P06 | --no-jinja | ok | sin fuga | - | 3319 |  |
| P07 | --no-jinja | ok | **LEAK** | thought=1, thinking_process=1 | 5869 |  |
| P08 | --no-jinja | ok | **LEAK** | thought=1, thinking_process=1 | 3661 |  |
| P09 | --no-jinja | ok | sin fuga | - | 4886 |  |
| P10 | --no-jinja | ok | **LEAK** | thought=1, thinking_process=1 | 7273 |  |
| P11 | --no-jinja | ok | sin fuga | - | 2033 |  |
| P12 | --no-jinja | ok | **LEAK** | thought=1, thinking_process=1 | 8939 |  |
| N01 | --no-jinja | ok | sin fuga | - | 2848 |  |
| N02 | --no-jinja | ok | **LEAK** | thought=1, thinking_process=1, self_correction=1 | 9052 |  |
| N03 | --no-jinja | ok | **LEAK** | thought=1, thinking_process=1, self_correction=1 | 11323 |  |
| N04 | --no-jinja | ok | **LEAK** | thought=1, thinking_process=1 | 6626 |  |
| N05 | --no-jinja | ok | **LEAK** | thought=1, thinking_process=1 | 4389 |  |
| N06 | --no-jinja | ok | sin fuga | - | 4817 |  |
| N07 | --no-jinja | ok | sin fuga | - | 4106 |  |
| N08 | --no-jinja | ok | **LEAK** | thought=1, thinking_process=1 | 10944 |  |

## Parejas `--jinja` vs `--no-jinja` (misma pregunta)

| ID | `--jinja` | `--no-jinja` | lectura |
|---|---|---|---|
| P01 | sin fuga | sin fuga | ninguno |
| P02 | sin fuga | sin fuga | ninguno |
| P03 | sin fuga | LEAK | solo --no-jinja |
| P04 | LEAK | LEAK | ambos LEAK |
| P05 | sin fuga | sin fuga | ninguno |
| P06 | sin fuga | sin fuga | ninguno |
| P07 | LEAK | LEAK | ambos LEAK |
| P08 | sin fuga | LEAK | solo --no-jinja |
| P09 | sin fuga | sin fuga | ninguno |
| P10 | LEAK | LEAK | ambos LEAK |
| P11 | sin fuga | sin fuga | ninguno |
| P12 | LEAK | LEAK | ambos LEAK |
| N01 | sin fuga | sin fuga | ninguno |
| N02 | LEAK | LEAK | ambos LEAK |
| N03 | LEAK | LEAK | ambos LEAK |
| N04 | LEAK | LEAK | ambos LEAK |
| N05 | LEAK | LEAK | ambos LEAK |
| N06 | sin fuga | sin fuga | ninguno |
| N07 | sin fuga | sin fuga | ninguno |
| N08 | LEAK | LEAK | ambos LEAK |

Patrón `--jinja` LEAK / `--no-jinja` sin fuga: **0**; patrón inverso: **2**.
Criterio H2 (original): respaldada solo si ≥3/4 pares con el primer patrón y 0 inversos.

## Brazo DIA (control)

| ID | estado | LEAK | chars | wall_s |
|---|---|---|---:|---:|
| P01 | ok | sin fuga | 1302 | 0.1 |
| P02 | ok | sin fuga | 1710 | 7.5 |
| P03 | ok | sin fuga | 1390 | 0.1 |
| P04 | ok | sin fuga | 1276 | 0.1 |
| P05 | ok | sin fuga | 1513 | 0.1 |
| P06 | ok | sin fuga | 1263 | 7.9 |
| P07 | ok | sin fuga | 1378 | 0.1 |
| P08 | ok | sin fuga | 195 | 2.6 |
| P09 | ok | sin fuga | 1500 | 0.1 |
| P10 | ok | sin fuga | 1358 | 7.6 |
| P11 | ok | sin fuga | 1267 | 0.1 |
| P12 | ok | sin fuga | 1060 | 0.1 |
| N01 | ok | sin fuga | 1110 | 922.6 |
| N02 | ok | sin fuga | 557 | 390.5 |
| N03 | ok | sin fuga | 883 | 0.1 |
| N04 | ok | sin fuga | 483 | 412.2 |
| N05 | ok | sin fuga | 147 | 4.0 |
| N06 | ok | sin fuga | 871 | 0.2 |
| N07 | ok | sin fuga | 81 | 0.7 |
| N08 | ok | sin fuga | 1095 | 0.1 |

## Límites honestos

- La regex mide **fuga de razonamiento interno en inglés**, no calidad clínica ni
  corrección de las respuestas; la clasificación final de los casos positivos debe
  auditarse a mano sobre el crudo (como en `02_EVIDENCIA_FUGA.md`).
- Sin semilla fija y sin repetición por pregunta dentro de un brazo: la diferencia
  entre banderas es una observación de tasa, no una prueba causal.
- El cegado es procedimental, no independiente.

## Auditoría manual y cierre (2026-12-28 17:03)

- **20/20 positivos son fugas reales**: revisados uno a uno sobre `<ID>_raw.txt`, todos
  muestran `thought` + `Here's a thinking process ...` en inglés y razonamiento numerado
  paso a paso inmediatamente después de la pregunta en español. **0 falsos positivos**.
- **Barrido amplio de los 20 negativos** (`<think>`, `Understand the User's Goal`,
  `Deconstruct the Prompt/Request`, `Identify the core request`, `let me draft`):
  **0 sospechosos**. El conteo 20/40 queda limpio.
- **Completitud**: DIA 20/20, MedGemma 40/40, **0 timeouts**, **1 intento por corrida**,
  `*_stderr.txt` vacíos en las 40 corridas; `MEDGEMMA ARM: 40/40 / FIN` en el log.
- **Veredicto H2 (bandera `--jinja`)**: **refutada**. Pares `--jinja` LEAK /
  `--no-jinja` sin fuga = **0**, inversos = **2**; tasas 45,0 % vs 55,0 %, ambas con
  fuga masiva. La fuga de razonamiento es estocástica por generación y **no** depende
  de `--jinja` (criterio original: ≥3/4 y 0 inversos).
- **Cierre**: C3 ampliado cerrado. El caso Google sigue armado pero **sin enviar**
  (`../CASO_GOOGLE_LEAKING_MEDGEMMA_20261228/`, `MANIFEST_SHA256.txt`), a la espera
  de decisión explícita del usuario.

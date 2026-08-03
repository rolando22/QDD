# flight-group-cronjob
> Versión: (job) | Última actualización: 07-07-2026

**Job de sincronización de vuelos (delta).** Cron que ejecuta la sincronización incremental
(delta) de vuelos desde el core (`flight-delta-core`): trae los cambios de la malla de
vuelos y los aplica. Mantiene el catálogo de vuelos actualizado por diferencias.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Corre como job** (cron) · **Llamo a**: `flight-delta-core`

---

## Stack
- Node.js + NestJS + cron · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `execute-flight-delta-core` | Ejecuta la sincronización delta de vuelos |

---

## Flujo principal
```
1. Scheduler → execute-flight-delta-core
2. flight-delta-core → cambios (delta) de la malla → aplica
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Sincronización **incremental** (delta) de la malla de vuelos. Complementa a `flight-status-extractor-ms` (estado).

# compensations-bl
> Versión: (bl/ms) | Última actualización: 07-07-2026

Capa de negocio de **compensaciones** (cálculo por período). Calcula las compensaciones de un período, envía las compensaciones a los afectados y genera el reporte. Es el motor de cálculo de compensaciones (complementa a `wallet-compensation-ms`).

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: backoffice de compensaciones (HTTP `calculate-period`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `calculate-period` | Calcula compensaciones del período |
| `send-compensation` / `send-compensations-report` | Envía/reporta |

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/calculate-period` | Calcular período |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Cálculo de **compensaciones** por período; complementa a `wallet-compensation-ms` (aplicación en wallet).

# corporate-reports-bl
> Versión: (bl/ms) | Última actualización: 07-07-2026

Capa de negocio de **reportes corporativos**. Genera reportes de bookings/reemisiones y devoluciones para las empresas (reporte semanal, reemisión), consultable desde el portal. Es la reportería del canal B2B.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: portal corporativo, `corporate-reports-job` (HTTP `v1/booking/*`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `get-reemission` / `create-reemission` | Reemisiones |
| `booking-refund` | Devolución de booking |
| `find-weekly-report-file-by-id` | Reporte semanal |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/v1/booking/reemission` | Reemisiones |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Reportería B2B (reemisiones, reportes semanales). Se dispara con `corporate-reports-job`. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).

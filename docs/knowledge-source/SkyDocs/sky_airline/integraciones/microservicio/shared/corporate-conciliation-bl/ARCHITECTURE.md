# corporate-conciliation-bl
> Versión: (bl/ms) | Última actualización: 07-07-2026

Capa de negocio de **conciliación corporativa**. Concilia las compras/bookings del canal B2B (cuadra lo comprado con lo pagado/facturado). Es la cuadratura financiera del canal corporativo.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: finanzas/backoffice (HTTP `v1/coincillation/bookings`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `conciliation` / `buy` | Concilia compras/bookings |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/coincillation/bookings` | Conciliar bookings |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Conciliación **B2B** (typo `coincillation` en la ruta). Relacionado con `corporate-conciliation`/`financial-cron-jobs`. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).

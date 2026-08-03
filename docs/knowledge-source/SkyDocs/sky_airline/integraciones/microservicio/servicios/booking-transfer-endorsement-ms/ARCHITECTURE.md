# booking-transfer-endorsement-ms
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio de **transferencia/endoso de reserva** (datos/ejecución). Crea la transferencia/endoso de la reserva. Es la capa MS del par con `booking-transfer-endorsement-bl`. (Conserva scaffold de plantilla.)

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `booking-transfer-endorsement-bl` (HTTP `create/booking-transfer-endorsement/v1`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/create/booking-transfer-endorsement/v1` | Crear endoso |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Capa MS del endoso; par con `booking-transfer-endorsement-bl`. Conserva scaffold (`jsonplaceholder`).

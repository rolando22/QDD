# groups-booking-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **reservas de grupos**. Gestiona las reservas grupales (más de N
pasajeros): consulta por PNR, valida documentos, actualiza el grupo de pasajeros y maneja
la auditoría de la reserva grupal. Es el backend de `skyin-groups-booking`.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `skyin-groups-booking` (backoffice), flujos de grupos (HTTP `v1/booking`, `v1/booking/audit`)
- **Llamo a**: `booking`

---

## Stack
- Node.js + NestJS · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `get-booking-by-pnr` | Reserva grupal por PNR |
| `validate-document` | Valida documentos de los pasajeros |
| `update-passenger-group` | Actualiza el grupo de pasajeros |
| `get-audit-booking-by-pnr` / `update-audit-booking-solved` | Auditoría de la reserva |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/v1/booking` · `/v1/booking/audit` | Reserva grupal / auditoría |

---

## Flujo principal
```
1. skyin-groups-booking → GET /v1/booking (PNR)
2. update-passenger-group / validate-document → gestiona el grupo
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Backend de `skyin-groups-booking` (backoffice de grupos). Par con `groupsales-quotes-bl` (cotización de grupos).

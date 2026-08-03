# booking-transfer-endorsement-bl
> Versión: (bl/ms) | Última actualización: 07-07-2026

Capa de negocio de **transferencia/endoso de reserva**. Valida el endoso (transferir el valor de una reserva a otra persona/ticket). Es el backend del MFE `mmb-endorsement`. (Conserva scaffold de plantilla.)

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `mmb-endorsement` (HTTP)
- **Par**: `booking-transfer-endorsement-ms`

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `endorsement-validate` | Valida el endoso |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Backend de `mmb-endorsement` (endoso de ticket). Ver [flujo-mmb.md](../../../../flujos/flujo-mmb.md).

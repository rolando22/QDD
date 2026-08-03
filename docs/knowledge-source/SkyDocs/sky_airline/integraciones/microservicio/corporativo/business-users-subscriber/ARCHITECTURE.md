# business-users-subscriber
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio **suscriptor de usuarios B2B**. Consume el evento de nueva sucursal para admin (`new-branchoffice-to-admin`) y asocia la sucursal al usuario administrador. Es el consumer de sincronización de usuarios/sucursales del B2B.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Upstream mío** (RabbitMQ): `new-branchoffice-to-admin`
- **Llamo a**: `business-users`

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `add-branchoffice-to-admin` | Asocia sucursal al admin |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Consumer de `business-users` (vhost `corporate`); asocia sucursales a admins. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).

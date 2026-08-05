# booking-management-publisher-ms
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio **publicador de gestión de registro/booking**. Publica los eventos del registro de venta hacia el pipeline (registry-management). Es un publisher del dominio ventas.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: registry/venta (HTTP `v1/registry-management/publisher`)
- **Publico** (RabbitMQ): registry

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `registry` | Publica el registro |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Publisher del registro de venta; complementa a `registry-management-publisher-ms`. Ver [flujo-compra.md](../../../../flujos/flujo-compra.md).

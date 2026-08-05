# business-branchoffices-publisher
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio **publicador de sucursales B2B**. Publica a RabbitMQ los eventos de sucursal (alta/cambio) para sincronizar el resto del ecosistema corporativo. Es el 'lado publisher' de las sucursales.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: gestión de sucursales (HTTP `/publish/branchoffice`)
- **Publico** (RabbitMQ): eventos de sucursal

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `publish-branch` | Publica el evento de sucursal |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Publisher de sucursales; par con `business-branchoffices`. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).

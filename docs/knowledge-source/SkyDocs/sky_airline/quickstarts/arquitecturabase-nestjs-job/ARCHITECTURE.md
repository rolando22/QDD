# arquitecturabase-nestjs-job
> Versión: 1.0.0 (plantilla, "ms-arquitecturabase-nestjs") | Última actualización: 14-07-2026

**Plantilla / quickstart de referencia** para **jobs programados (cron) y microservicios NestJS** en Sky. No es un servicio productivo: es el scaffold del que derivan los `*-cron-job`/`*-job` y varios MS NestJS del ecosistema (p. ej. `queue-no-show-cron-job`, `service-management-cron-job`, `acepta-integration-ms`). Define la **Clean Architecture** de NestJS (application-core / infraestructure) con auth, clientes HTTP y persistencia Mongo.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Rol**: plantilla base (quickstart). Se **copia** como punto de partida de nuevos jobs/MS NestJS.
- **No tiene** lógica de negocio propia; trae stubs de `auth`, `fetch-user`, `user`, clientes y persistencia.

---

---

## Stack

- Runtime: **Node.js + NestJS 7**
- Scheduler: `@nestjs/schedule` (para variantes cron)
- Base de datos: **MongoDB** (Mongoose 5)
- Arquitectura: **Clean Architecture** (`src/microservice/{application-core, infraestructure}`)

---

## Estructura de referencia

```
src/microservice/
├── application-core/
│   ├── auth/           # autenticación
│   ├── fetch-user/     # caso de uso de ejemplo
│   └── user/           # dominio de ejemplo
├── infraestructure/
│   ├── clients/        # clientes HTTP a otros servicios
│   └── persistence/    # MongoDB (schemas + gateways)
```

Convención que replican los jobs/MS NestJS: casos de uso en `application-core`, integraciones y persistencia en `infraestructure`. Para un cron real se agrega un `user-interface/jobs/*.job.ts` con `@Cron(...)`.

---

## Cómo usar

```bash
# Clonar como base de un nuevo job/MS NestJS
npm install
npm run start:dev
# Agregar user-interface/jobs/<x>.job.ts con @Cron para un cron job
```

---

## Notas especiales

- **Referencia arquitectónica, no runtime**: los ARCHITECTURE.md de jobs/MS NestJS derivados deberían apuntar a esta plantilla para su estructura `application-core / infraestructure`.
- **NestJS 7** (versión de la plantilla) → los servicios derivados suelen arrastrar esta versión; candidata a actualización.
- El `name` del paquete (`ms-arquitecturabase-nestjs`) reaparece en los derivados que no lo cambiaron (p. ej. `acepta-integration-ms`).
- Convive con `arquitectura-base-nodejs` (Express), `arquitecturabase-singlenestjs-ms`, `arquitecturabase-application`.

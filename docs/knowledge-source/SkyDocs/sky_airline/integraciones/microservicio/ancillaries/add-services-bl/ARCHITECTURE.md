# add-services-bl
> Versión: 1.3.0 | Última actualización: 07-07-2026

Capa de negocio (BL) para **agregar servicios adicionales a una reserva** desde el
flujo *Manage My Booking (MMB)*. Traduce la solicitud del portal a la forma que
espera `add-services-ms`, resolviendo casos especiales como mascotas en cabina o
bodega (códigos SSR), y delega la ejecución en el microservicio de servicios de
Sabre.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: portal MMB / gestión de reservas (HTTP `POST /v1/services/add`)
- **Llamo a**: `add-services-ms` (HTTP → ejecuta el alta contra Sabre)
- Ver [flujo-compra.md](../../../../flujos/flujo-compra.md) y [flujo-mmb.md](../../../../flujos/flujo-mmb.md)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — DB `add-services-bl-qa`
- Auth: `@skyairline/lib-auth`
- HTTP client: `@nestjs/axios`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `add-services-mmb` | `POST /v1/services/add` | Transforma el request MMB (incluye lógica de mascotas cabina `0BT` / bodega `037`) y llama a `add-services-ms` |

---

## HTTP API

**Base path**: `/v1/services`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/services/add` | Agrega servicios a la reserva desde MMB |

---

## Dependencias externas (HTTP)

| Servicio | Config key URL | Valor QA | Uso |
|----------|----------------|----------|-----|
| `add-services-ms` | `URL_ADD_SERVICES_MS` | `http://add-services-ms-auto-deploy...:3000` | Ejecuta el alta de servicios (Sabre); auth `x-api-key` + `authorization` |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant FE as Portal MMB
    participant BL as add-services-bl
    participant MS as add-services-ms
    participant SAB as Sabre

    FE->>BL: POST /v1/services/add
    BL->>BL: buildRequest (resuelve SSR mascotas cabina/bodega)
    BL->>MS: POST /v1/services/sabre/dc/mto/add
    MS->>SAB: alta de servicios
    MS-->>BL: respuesta
    BL-->>FE: BuildResponse
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/add-services-bl-qa.yml`

---

## Problemas detectados

| Prioridad | Problema | Ubicación | Sugerencia |
|-----------|----------|-----------|------------|
| Media | Códigos SSR de mascotas hardcodeados (cabina `0BT`, bodega `037`) | `application-core/add-services/use-cases/add-services-mmb.interactor.ts` | Mover a `ConfigService` (`PETS_CODES`, ya previsto) |
| Baja | `console.log` en producción | mismo interactor | Reemplazar por `Logger` |

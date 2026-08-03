# events_ms
> Versión: 1.0.0 (Express hexagonal) | Última actualización: 14-07-2026

Microservicio **transversal de integración** de Sky (nombre histórico "events"). Reúne varias capacidades compartidas: crear **tickets de soporte en KeepCon**, consultar **catálogo de bancos**, **confirmar reservas (booking commit)** contra el PSS **Galaxy** (Connect Point) vía SOAP, y exponer un **catálogo de microservicios con su documentación AsyncAPI**. Actúa como puente REST↔SOAP hacia sistemas de reservas y de moderación/soporte.

> ⚠️ El nombre `events_ms` es engañoso: hoy **no** es un registro de eventos de negocio, sino un hub de integración (KeepCon + banks + booking/Galaxy + catálogo asyncapi).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Usado por (HTTP)**: canales/servicios que necesitan crear tickets KeepCon, listar bancos, confirmar booking en Galaxy o consultar el catálogo asyncapi.
- **Yo llamo**:
  - `KEEPCON` (REST) — creación de tickets de moderación/soporte
  - `Connect Point - Galaxy` (**SOAP**, `WS-Reservation`) — commit de reserva en el PSS
  - `PSS` (REST), `NOTIFICATION` (REST), `THIS` (self/health)
- **Base de datos**: MongoDB — colección `microservice` (catálogo de microservicios + docs AsyncAPI).

---

---

## Stack

- Runtime: **Node.js + Express 4**, arquitectura **hexagonal** (`source/{application-core, infraestructure, user-interface}`)
- Base de datos: **MongoDB** (Mongoose 5) — `microservice.model.js`
- Integraciones: **SOAP** (Galaxy, con conversores XML↔JSON) + **REST** (KeepCon, PSS, Notification)
- Validación: express-validator

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/keepcon/ticket` | Crear ticket de soporte en KeepCon |
| `GET` | `/banks` · `/banks/:code` | Catálogo de bancos (todos / por código) |
| `POST` | `/booking/commit` | Confirmar/commit de reserva en Galaxy (PSS, SOAP) |
| `GET` | `/microservices` | Listar catálogo de microservicios |
| `GET` | `/microservices/:name/asyncapi-docs` | Documentación AsyncAPI de un microservicio |

---

## Casos de uso (interactors)

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `GetMicroservicesListInteractor` | GET /microservices | Lista de microservicios registrados |
| `GetAsyncApiDocsInteractor` | GET /microservices/:name/asyncapi-docs | Devuelve la spec AsyncAPI del MS |
| (booking) | POST /booking/commit | Commit de reserva vía Galaxy SOAP |
| (keepcon) | POST /keepcon/ticket | Alta de ticket KeepCon |

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `microservice` | Registro de microservicios y su documentación AsyncAPI |

---

## Dependencias externas

| Servicio | Protocolo | Cliente | Uso |
|----------|-----------|---------|-----|
| Galaxy (Connect Point / PSS) | **SOAP** | `Connect Point - Galaxy/WS-Reservation` | Commit de reserva |
| KeepCon | REST | `KEEPCON` | Tickets de soporte/moderación |
| PSS | REST | `PSS` | Passenger service system |
| Notification | REST | `NOTIFICATION` | Notificaciones |

> URLs/credenciales por config en `infraestructure/services/*/Config` + `configuration-qa-k8s`.

---

## Flujo principal (booking commit)

```mermaid
sequenceDiagram
    participant CH as Canal
    participant EV as events_ms
    participant GAL as Galaxy (PSS SOAP)

    CH->>EV: POST /booking/commit (JSON)
    EV->>EV: convert-json-to-xml
    EV->>GAL: WS-Reservation commit (SOAP/XML)
    GAL-->>EV: Respuesta SOAP
    EV->>EV: convert-xml-to-json
    EV-->>CH: Resultado del commit (JSON)
```

---

## Notas especiales

- **Nombre engañoso**: corregir la idea de "registro de eventos". Es un hub de integración multi-propósito. Renombrar/segmentar sería deseable.
- **Puente REST↔SOAP**: la pieza más delicada es la integración SOAP con Galaxy (conversores XML↔JSON propios en `SOAP/Helpers`).
- **Excepción arquitectónica**: Express hexagonal (no NestJS). Node/Express clásico dentro de dominio NestJS.
- El catálogo `microservices` + `asyncapi-docs` sugiere un rol de "service registry" documental — verificar si sigue vigente o quedó legacy.

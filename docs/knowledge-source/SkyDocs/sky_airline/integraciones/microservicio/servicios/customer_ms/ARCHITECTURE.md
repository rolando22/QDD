# customer_ms
> Versión: 1.0.0 (Express hexagonal) | Última actualización: 14-07-2026

Microservicio de **clientes** del área de servicios/atención de Sky. Mantiene en MongoDB el **perfil del cliente** y sus **tickets de atención** (casos/consultas), exponiendo un CRUD de consulta y upsert. Es la fuente de datos de cliente para los canales de atención (contact center, formularios de contacto, etc.).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Usado por (HTTP)**: canales de atención/servicios que consultan o actualizan el perfil y los tickets del cliente (p. ej. `contact-web`, `mmb-contact-form`, `ms-service-management`).
- **Auth**: `auth-cloud` (`AUTH_CLOUD_URL`) en el middleware.
- **Base de datos**: MongoDB (`MONGO_URL`) — colecciones `customer`, `ticket`, `event`.

---

---

## Stack

- Runtime: **Node.js + Express 4**, arquitectura **hexagonal** (`Source/{Application Core, Infraestructure, User Interface}`)
- Base de datos: **MongoDB** (Mongoose 5)
- Validación: express-validator

---

## HTTP API

| Método | Endpoint | Caso de uso | Descripción |
|--------|----------|-------------|-------------|
| `GET` | `/health` · `/live` · `/ready` | — | Healthchecks (k8s) |
| `GET` | `/customer/profile` | `CustomerGetBy` | Obtener perfil del cliente |
| `PUT` | `/customer/profile` | `CustomerUpsert` | Crear/actualizar perfil |
| `GET` | `/customer/ticket` | `GetTicketById` | Obtener ticket de atención |
| `PUT` | `/customer/ticket` | `CustomerTicketUpsert` | Crear/actualizar ticket |

---

## Casos de uso (interactors)

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `CustomerGetBy` | GET /customer/profile | Busca cliente por criterio |
| `CustomerUpsert` | PUT /customer/profile | Alta/actualización de perfil |
| `GetTicketById` | GET /customer/ticket | Ticket por id |
| `CustomerTicketUpsert` | PUT /customer/ticket | Alta/actualización de ticket |

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `customer` | Perfil del cliente (contacto, datos personales) |
| `ticket` | Tickets/casos de atención del cliente |
| `event` | Eventos del dominio |

---

## Variables de entorno

```
MONGO_URL
AUTH_CLOUD_URL
```

---

## Flujo principal

```
1. Canal de atención autentica (auth-cloud)
2. GET /customer/profile → CustomerGetBy → Mongo customer
3. Se abre/actualiza un caso → PUT /customer/ticket → CustomerTicketUpsert → Mongo ticket
4. Actualización de datos → PUT /customer/profile → CustomerUpsert
```

---

## Notas especiales

- **Perfil + tickets**: no es sólo "datos de contacto" (descripción previa); también gestiona los tickets/casos de atención.
- **Excepción arquitectónica**: Express hexagonal (no NestJS). Complementa a `client-bl`/`accounts-ms`; verificar solapamiento.
- Patrón upsert (PUT idempotente) para perfil y ticket.

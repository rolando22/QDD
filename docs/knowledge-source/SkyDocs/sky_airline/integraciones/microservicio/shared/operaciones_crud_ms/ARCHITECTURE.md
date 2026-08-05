# operaciones_crud_ms
> Versión: 1.0.0 (Express + TS) | Última actualización: 14-07-2026

Microservicio **CRUD/persistencia del passreader (operaciones de embarque)** de Sky. Es la capa de datos que respalda a `operaciones_ms`: mantiene en MongoDB los **vuelos**, **pasajeros** y **estaciones/terminales** de la operación de embarque, y sincroniza esos datos desde **INK** (sistema de reservas/DCS). Expone el CRUD (crear, consultar, actualizar, abrir/cerrar embarque, board/unboard) que consume el gateway de operaciones en tiempo real.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Usado por (HTTP)**: `operaciones_ms` (gateway realtime del passreader) para toda su persistencia.
- **Yo llamo (HTTP)**:
  - **INK** (`application/services/INK`) — carga de datos de vuelos/pasajeros desde el sistema de reservas/DCS.
  - `auth-cloud` / sky-auth (`AUTH_API_URL`, `AUTH_API_KEY`, `AUTH_API_TOKEN`) — autenticación.
- **Base de datos**: **MongoDB** propio — colecciones `flight`, `passenger`, `station`.
- **Par de aplicación**: `operaciones_ms`. Relacionado con `ops-crud-station`.

---

---

## Stack

- Runtime: **Node.js + Express 4 + TypeScript** (`application/{usecases,services}`, `controllers`, `routes`, `models`, `loaders`)
- Base de datos: **MongoDB** (Mongoose 5) — schemas en `models/schemas/`
- Integraciones: cliente **INK** (`services/INK`), `auth-cloud`
- HTTP client: Axios

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/flights/` | Listar vuelos |
| `POST` | `/flights/query` | Consultar vuelos |
| `POST` | `/flights/seat-plan` | Plano de asientos del vuelo |
| `PUT` | `/flights/` · `/flights/trigger-list-update` | Actualizar vuelo / disparar update de lista |
| `PUT` | `/flights/open-board` · `/flights/close-board` | Abrir / cerrar embarque |
| `GET` | `/passengers/` | Listar pasajeros |
| `POST` | `/passengers/query` | Consultar pasajeros |
| `PUT` | `/passengers/board` · `/passengers/unboard` | Embarcar / desembarcar |
| `PUT` | `/passengers/` · `/passengers/trigger-list-update` | Actualizar pasajero / lista |
| `GET` | `/stations/` · `POST /stations/query` | Estaciones (listar / consultar) |
| `POST` | `/stations/` · `PUT /stations/` | Crear / actualizar estación |
| `GET` | `/terminals/:station` | Terminales por estación |

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `flight` | Vuelos de la operación (estado de embarque, seat-plan) |
| `passenger` | Pasajeros por vuelo (estado board/unboard) |
| `station` | Estaciones/aeropuertos y sus terminales |

---

## Dependencias externas (HTTP)

| Servicio | Config key | Cuándo se llama |
|----------|-----------|-----------------|
| `INK` (reservas/DCS) | config `services/INK` | Cargar/sincronizar vuelos y pasajeros |
| `auth-cloud` / sky-auth | `AUTH_API_URL` / `AUTH_API_KEY` / `AUTH_API_TOKEN` | Autenticación / logging |

---

## Variables de entorno (relevantes)

```
ENVIRONMENT
MONGO / DB (conexión Mongoose)
AUTH_API_KEY, AUTH_API_TOKEN, APP_LOGGING_KEY, APP_NAME
# INK: config en application/services/INK/config
```

---

## Flujo principal

```mermaid
sequenceDiagram
    participant OMS as operaciones_ms
    participant CRUD as operaciones_crud_ms
    participant INK as INK (DCS/reservas)
    participant DB as MongoDB

    OMS->>CRUD: POST /flights/query
    CRUD->>INK: Sincroniza vuelos/pasajeros
    CRUD->>DB: Upsert flight/passenger/station
    CRUD-->>OMS: Datos operacionales
    OMS->>CRUD: PUT /passengers/board
    CRUD->>DB: Actualiza estado del pasajero
    CRUD-->>OMS: OK (operaciones_ms hace broadcast por socket)
```

---

## Notas especiales

- **Capa de datos de `operaciones_ms`**: documentar juntos. `operaciones_ms` no toca Mongo directo; delega todo aquí.
- **Fuente INK**: los datos de vuelos/pasajeros se hidratan desde INK (DCS/reservas), no se crean a mano.
- **Excepción arquitectónica**: Express + TS (no NestJS). "Microservicio de gestión de datos del nuevo passreader y proyectos de operaciones".
- Solapa dominio con `ops-crud-station` (estaciones) — verificar límites.

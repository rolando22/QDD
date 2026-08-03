# operaciones_ms
> Versión: 1.0.0 (Express + TS) | Última actualización: 14-07-2026

Microservicio de **operaciones de vuelo / embarque (passreader)** de Sky. Es la capa de aplicación en tiempo real que usa el personal de aeropuerto para gestionar el **boarding**: consultar la malla de vuelos y su lista de pasajeros, abrir/cerrar embarque, embarcar/desembarcar pasajeros, generar manifiestos y reportes (emergencia, follow-up). Empuja actualizaciones en vivo a los dispositivos/terminales vía **WebSocket (socket.io)** y persiste todo a través de `operaciones_crud_ms`. Es el par "de aplicación/tiempo real" del CRUD operacional.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Usado por (HTTP + WebSocket)**: apps/terminales de embarque (passreader) del aeropuerto.
- **Yo llamo (HTTP)**:
  - `operaciones_crud_ms` (`OPERACIONES_CRUD_URL`) — **toda** la persistencia de vuelos, pasajeros, terminales (GET/POST/PUT).
  - `auth-cloud` / auth API (`AUTH_API_URL`) — validación de sesión y query de logs.
- **WebSocket**: expone socket.io (en `loaders/express.ts`); los `jobs` disparan cargas y broadcasts en vivo de datos de vuelos/pasajeros.
- **Par de datos**: `operaciones_crud_ms` (este MS no toca Mongo directo para el dominio; delega en el CRUD).

---

---

## Stack

- Runtime: **Node.js + Express 4 + TypeScript**, estructura por capas (`application/{usecases,services}`, `controllers`, `routes`, `jobs`, `loaders`)
- Realtime: **socket.io** (WebSocket) para push de estado de vuelos/pasajeros
- HTTP client: Axios hacia `operaciones_crud_ms` y auth
- Jobs: cargadores periódicos que emiten datos por socket (boarding, load flights, short/long load passengers)

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/flights/query` | Consultar vuelos |
| `PUT` | `/flights/update-list` | Actualizar lista de vuelos |
| `PUT` | `/flights/open-board` · `/flights/close-board` | Abrir / cerrar embarque de un vuelo |
| `GET` | `/passengers/` | Listar pasajeros |
| `POST` | `/passengers/query` | Consultar pasajeros |
| `POST` | `/passengers/manifest` | Manifiesto de pasajeros |
| `PUT` | `/passengers/update-list` | Actualizar lista de pasajeros |
| `PUT` | `/passengers/board` · `/passengers/unboard` | Embarcar / desembarcar pasajero |
| `POST` | `/reports/emergency` · `/reports/follow-up` | Reportes de emergencia / seguimiento |
| `GET` | `/terminals/:station` | Terminales por estación |
| `GET` | `/sockets/` | Info de la conexión socket |

---

## Casos de uso (application/usecases)

`flight`, `passenger`, `report`, `terminal` — cada uno orquesta validación + llamadas al CRUD + emisión por socket.

---

## Dependencias externas (HTTP)

| Servicio | Config key | Cuándo se llama |
|----------|-----------|-----------------|
| `operaciones_crud_ms` | `OPERACIONES_CRUD_URL` | Persistencia de vuelos, pasajeros, terminales (todas las operaciones) |
| `auth-cloud` / auth API | `AUTH_API_URL` | Autenticación / query de logs |

---

## Jobs (socket.io)

| Job | Función |
|-----|---------|
| `trigger-load-flights-data` | Carga y emite datos de vuelos |
| `trigger-short-load-passengers-data` / `trigger-long-load-passengers-data` | Carga (corta/larga) y emite datos de pasajeros |
| `trigger-boarding-flights-passengers-data` | Emite estado de embarque en vivo |

---

## Variables de entorno (relevantes)

```
OPERACIONES_CRUD_URL   # backend de persistencia (operaciones_crud_ms)
AUTH_API_URL           # auth-cloud / auth
```

---

## Flujo principal (embarque en vivo)

```mermaid
sequenceDiagram
    participant T as Terminal passreader
    participant OMS as operaciones_ms
    participant CRUD as operaciones_crud_ms

    T->>OMS: WebSocket connect + POST /flights/query
    OMS->>CRUD: Consulta vuelos/pasajeros
    OMS-->>T: Lista inicial (HTTP) + suscripción socket
    T->>OMS: PUT /passengers/board (embarca pax)
    OMS->>CRUD: Actualiza estado del pasajero
    OMS-->>T: Broadcast socket.io (lista actualizada a todas las terminales)
    Note over OMS: jobs recargan datos y emiten por socket periódicamente
```

---

## Notas especiales

- **Realtime real**: no es sólo REST; el valor está en el socket.io que sincroniza el estado de embarque entre terminales. Los `jobs` son cargadores que emiten por socket.
- **Delegación total al CRUD**: `operaciones_ms` no maneja Mongo del dominio; toda la persistencia va a `operaciones_crud_ms` (`OPERACIONES_CRUD_URL`). Documentar ambos juntos.
- **Excepción arquitectónica**: Express + TS (no NestJS). Descripción del `package.json`: "Microservicio del nuevo passreader y proyectos de operaciones".

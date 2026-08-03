# servicios-boarding-pass-bff
> Versión: (bff) | Última actualización: 07-07-2026

**BFF de boarding pass.** Agrega la información necesaria para generar y enviar el
pase de embarque del pasajero: combina datos de la reserva, la estación (aeropuerto)
y el servicio de boarding pass. Es la fachada que usan los frontends/app para
obtener y enviar el boarding pass.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: app/portal (HTTP `boarding-pass`, `boarding-pass/send`)
- **Llamo a**: `boarding-pass-bl`, `booking-bl`, `ops-crud-station`
- Relacionado con [`skyapp-topic-messaging-hub`](../../marketing/skyapp-topic-messaging-hub/ARCHITECTURE.md) (push de boarding pass)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `boarding-pass` | `GET /boarding-pass` | Obtiene el pase de embarque (agrega reserva + estación) |
| `send-boarding-pass-bl` | `POST /boarding-pass/send` | Envía el boarding pass al pasajero |

---

## HTTP API

**Base path**: `/boarding-pass`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/boarding-pass` | Obtener boarding pass |
| `POST` | `/boarding-pass/send` | Enviar boarding pass |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| `boarding-pass-bl` | `boarding-pass-bl.client` | Genera el pase |
| `booking-bl` | `booking-bl.client` | Datos de la reserva |
| `ops-crud-station` | `ops-crud-station.client` | Datos de la estación/aeropuerto |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant APP as App / portal
    participant BFF as servicios-boarding-pass-bff
    participant BK as booking-bl
    participant BP as boarding-pass-bl

    APP->>BFF: GET /boarding-pass
    BFF->>BK: datos de la reserva
    BFF->>BP: genera el pase (+ estación via ops-crud-station)
    BFF-->>APP: boarding pass
    APP->>BFF: POST /boarding-pass/send → envío al pasajero
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

---

## Notas especiales

- Parte del flujo de **check-in/embarque**; su envío dispara push vía `skyapp-topic-messaging-hub` (evento `boarding-pass-request`).

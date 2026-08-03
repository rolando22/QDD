# contact-web
> Versión: 2.5.0 (gull-vue) | Última actualización: 14-07-2026

Backoffice web del **contact center / atención** de Sky. Permite a los agentes de atención buscar reservas por **PNR o RUT**, ver el detalle del booking y gestionar la interacción con el cliente, con una capa de **tiempo real (socket.io)** para chat/notificaciones. Se apoya en un `contact-ms` como backend.

> ⚠️ Corrige el doc previo: **no** es el "portal de agencias/GDS". Es la herramienta de atención al cliente (contact center).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Usado por**: agentes internos del contact center.
- **Yo llamo (HTTP + WS)**:
  - `contact-ms` (`VUE_APP_CONTACT_MS_URL`) — búsqueda de booking (`GET /v1/booking/:pnr`, `/v1/booking/:rut`) y gestión de contacto.
  - `auth-api` (`VUE_APP_AUTH_API_URL`) — autenticación.
  - **socket.io** — datos en tiempo real (`store/modules/socketsData.js`): chat/notificaciones.
- **Auth**: token + `VUE_APP_API_KEY`.

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | **Vue 2** + Vuex (base template `gull-vue`) |
| Realtime | **socket.io-client** (`socketsData` store) |
| HTTP | Axios (`api/request/contact.js`, `sky-auth.js`) |
| Auth | `auth-api` + guards (`src/auth`) |
| Build | vue-cli-service (`qa`/`stage`/…) |

---

## Endpoints consumidos

| Método | Endpoint | Servicio | Uso |
|--------|----------|----------|-----|
| `GET` | `/v1/booking/:pnr` | contact-ms | Buscar reserva por PNR |
| `GET` | `/v1/booking/:rut` | contact-ms | Buscar reserva por RUT del pasajero |
| WS | socket.io | — | Chat / notificaciones en tiempo real |

---

## Estructura principal

```
src/
├── api/
│   ├── request/            # contact.js, contac-request.js, dashboard-requests.js, sky-auth-requests.js
│   └── sky-auth.js
├── store/modules/          # socketsData (WebSocket), dashboardData, notificationData, config, sidebars
├── components/             # dashboards, card, common, arrow
├── auth/                   # guards
└── lang/i18n
```

---

## Flujo principal

```
1. Agente hace login (auth-api) → conecta socket.io
2. Busca reserva por PNR o RUT → GET /v1/booking/:id (contact-ms)
3. Ve detalle del booking y gestiona el caso
4. Notificaciones/chat llegan por socket.io (socketsData)
```

---

## Notas especiales

- **Descripción previa incorrecta**: estaba documentado como portal de agencias/GDS. El código (búsqueda por PNR/RUT + sockets + contact-ms) es claramente contact center.
- **Realtime**: el store `socketsData` mantiene la conexión socket.io — no es una SPA REST pura.
- **Base gull-vue**: comparte template con `portal-ticket-electronico` y otros backoffices.

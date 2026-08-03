# portal-ticket-electronico
> Versión: 2.1.0 | Última actualización: 14-07-2026

Backoffice web del **e-Ticket** (billete/comprobante electrónico) de Sky. Permite a operadores consultar y gestionar la emisión de e-Tickets (vista simple y detallada), documentos **misceláneos** (parcial, total y no referenciado), **carga masiva** de tickets, generación de **reportes** (reenvío, semanal, logs, tickets), administración de **métodos de pago**, creación de **payment links** de wallet y configuración de **bundles** y **entornos**. Frontend del dominio e-Ticket que se apoya en `ms-ticket-api`.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Usado por**: operadores internos (backoffice e-Ticket).
- **Yo llamo (HTTP + WebSocket)**:
  - `ms-ticket-api` (`VUE_APP_BASE_URL`) — API principal de e-Ticket: emisión, misceláneos, carga masiva, reportes, bundles, entornos. También expone **WebSocket** (`VUE_APP_SOCKET_URL`, socket.io) para estado en tiempo real (p. ej. progreso de carga masiva).
  - `auth-api` (`VUE_APP_AUTH_API_URL`) — autenticación/login.
  - `wallet` API (`VUE_APP_WALLET_API_URL`) — payment links / billetera.
  - servicio de **logging** de aplicación (`VUE_APP_APP_LOGGING_KEY` / `VUE_APP_API_KEY_LOGGING`).
- **Autenticación**: token de sesión + API keys por servicio; guards en el router.

Frontend puro: no publica eventos ni HTTP propios; consume `ms-ticket-api` y afines.

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | **Vue 2** + Vue Router 3 + Vuex (store modular) — base template `gull-vue` |
| Realtime | **socket.io-client** contra `ms-ticket-api` (`VUE_APP_SOCKET_URL`) |
| HTTP | Axios (instancias por servicio en `src/api/`) |
| Auth | `auth-api` (token) + guards en `src/auth/` |
| Build | vue-cli-service (`qa`/`stage`/`production`) |
| Package | `gull-vue` v2.1.0 |

---

## Módulos / rutas principales (Vue Router)

| Ruta | Módulo | Función |
|------|--------|---------|
| `/dashboard` | Dashboard | Tablero |
| `/simpleView` · `/detailedView` | e-Ticket | Consulta de e-Tickets (vista simple / detallada) |
| `/miscelaneo/partial` · `/total` · `/noreference` | Misceláneos | Documentos misceláneos (parcial, total, no referenciado) |
| `/bulkLoad/bulkLoadData` · `/bulkLoad/loadFiles` | Carga masiva | Cargar tickets en lote + estado de la carga |
| `/reports/resend` · `/weeklyReport` · `/logReport` · `/ticket_report` | Reportes | Reenvío, semanal, logs, tickets |
| `/payment-methods/create` · `/list` · `/view` · `/modify` | Métodos de pago | ABM de métodos de pago |
| `/createLink` | Wallet | Crear payment link |
| `/bundle/list` · `/create` · `/update/:id` | Config | ABM de bundles |
| `/environment/list` | Config | Listado de entornos |
| `/login` · `/forgot` · `/reset` · `/reset-password` | Sesión | Autenticación |

---

## Dependencias externas (HTTP / WS)

| Servicio | Config key (env) | URL en QA | Cuándo se llama |
|----------|------------------|-----------|-----------------|
| `ms-ticket-api` (HTTP) | `VUE_APP_BASE_URL` | `ms-ticket-api-qa.skyairline.com` | e-Ticket, misceláneos, carga masiva, reportes, bundles |
| `ms-ticket-api` (WebSocket) | `VUE_APP_SOCKET_URL` | `ms-ticket-api-qa.skyairline.com` | Estado en tiempo real (carga masiva, notificaciones) |
| `auth-api` | `VUE_APP_AUTH_API_URL` | `auth-api-qa.skyairline.com` | Login / sesión |
| `wallet` | `VUE_APP_WALLET_API_URL` | `dev-api.skyairline.com` | Payment link / billetera |
| logging de app | `VUE_APP_APP_LOGGING_KEY` / `VUE_APP_API_KEY_LOGGING` | — | Registro de logs de la app |

> Acceso vía API gateway con `VUE_APP_API_GATEWAY_SUBSCRIPTION_TOKEN` y `VUE_APP_API_KEY` por entorno.

---

## Variables de entorno (`.env.{local,qa,stage,production}`)

```
VUE_APP_BASE_URL                        # ms-ticket-api (HTTP)
VUE_APP_SOCKET_URL                      # ms-ticket-api (WebSocket socket.io)
VUE_APP_AUTH_API_URL                    # auth-api
VUE_APP_WALLET_API_URL                  # wallet API
VUE_APP_API_KEY                         # API key ms-ticket
VUE_APP_API_GATEWAY_SUBSCRIPTION_TOKEN  # subscription APIM
VUE_APP_APP_LOGGING_KEY / _TOKEN_LOGGING / _API_KEY_LOGGING   # logging de app
VUE_APP_ENV_NAME                        # nombre de entorno (dev/stage/prd)
```

---

## Estructura principal

```
src/
├── router.js               # dashboard, eticket, miscelaneo, bulkLoad, reports, payment-methods, wallet, config, sessions
├── api/
│   ├── request/            # ticket-api, bundle, payment-methods, report, dashboard, job-files, wallet-api, logging, sky-auth-requests, environment-requests
│   ├── sky-wallet.js, sky-auth.js, index.js
├── store/modules/          # authData, voucherData, reportData, pnrWallet, dashboardData, notificationData, bundlesData, ...
├── views/app/              # vistas por módulo
├── components/             # datatable, modals, dashboards, uiKits, common
└── auth/                   # guards de sesión
```

---

## Flujo principal

```
1. Operador hace login (auth-api) → token en sesión
2. Router aplica guard → carga módulo (e-Ticket / misceláneos / carga masiva / reportes / config)
3. Vista dispara acción Vuex → request axios a ms-ticket-api
   - Carga masiva: sube archivo → ms-ticket-api procesa → progreso vía WebSocket (socket.io)
   - Payment link: request a wallet API
4. Resultado se guarda en el store y se renderiza (tablas/reportes)
```

---

## Notas especiales

- **WebSocket real**: además del HTTP, mantiene conexión socket.io con `ms-ticket-api` (`VUE_APP_SOCKET_URL`) para estado en vivo — clave en carga masiva. No es un SPA REST puro.
- **Base template gull-vue**: comparte estructura (largeSidebar/verticalSidebar, uiKits) con otros backoffices Sky basados en el mismo template; el `name` del paquete sigue siendo `gull-vue`.
- API keys y subscription tokens embebidos en los `.env` versionados por entorno — revisar manejo de secretos.

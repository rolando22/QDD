# app-retail-payment-link
> Version: 1.8.0 | Ultima actualizacion: 07-05-2026

Muestra la reserva de un link de pago y prepara el contexto para que el usuario complete el cobro en el MFE de payment process. Resuelve el link recibido desde el shell `payment-link`, carga pasajeros/vuelos/montos desde Wallet, valida el responsable de la reserva y deja listo el estado compartido que consumen los pasos de pago.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posicion en el sistema

- **Me llaman**: `payment-link` root-config monta `@skyairline/app-retail-payment-link` en `/:language/:homeMarket/reservation/:id` y le pasa `currentPaymentLinkURL`.
- **Llamo a**: Wallet API (`/wallet/link/get-by-url`, `/wallet/order/:pnr`), `business-users` (`business/users/user/data`), `business-login` (`business/login/auth/me`, cliente definido pero no usado en el flujo principal), `search-flight-ms` via APIM (`farequoting/v1/search/flight`) y Butter CMS (`payment-link-idiomas` via `@sky/util-butter-cms`).
- **Downstream de mi**: `app-retail-payment-process` lee `@skyairline/util-payment-management-store` para `paymentId`, monto, canal, stage, success/failed URLs y payor; `flight-box`/carrito legacy reciben eventos `SEARCH_FLIGHT` y `selectflight`.
- **Upstream mio**: Wallet/Backoffice generan el link y su metadata; `payment-link` conserva el URL original y decide si la experiencia entra en modo corporativo con `isCorpo=true`.

---


---

## Stack

| Componente | Tecnologia |
|------------|------------|
| Framework | Vue 3.2 + Composition API |
| MFE | `single-spa-vue` 2.1 |
| Estado | Pinia 2.1 + stores compartidos `@skyairline/util-payment-management-store`, `@skyairline/util-business-store`, `@skyairline/util-login-store` |
| HTTP | Axios 1.6 |
| UI | `@skyairline/designsystem` + Ant Design Vue |
| i18n | `vue-i18n` + Butter CMS |
| Package name | `@skyairline/app-retail-payment-link` |

---

## APIs consumidas

| Servicio | Config key URL | URL QA | Cuando lo llama |
|----------|----------------|--------|-----------------|
| Wallet API | `VUE_APP_API_GATEWAY_ADDRESS` | `https://wallet-qa.skyairline.com` | `POST /wallet/link/get-by-url` resuelve la URL del link y `GET /wallet/order/:pnr` trae contacto de orden para stages distintos de `IS`/`WEB-IS`. |
| `business-users` | `VUE_APP_API_BASE_URL` + `VUE_APP_BUSINESS_USER_DATA_PATH` | `https://dev-api.skyairline.com/business/users/user/data` | Valida que el token corporativo pertenezca a un usuario valido antes de poblar el payor. |
| `business-login` | `VUE_APP_API_BASE_URL` + `VUE_APP_BUSINESS_LOGIN_AUTH_ME_PATH` | `https://dev-api.skyairline.com/business/login/auth/me` | Cliente disponible para validar `_sgqt_`; en el flujo leido no se invoca desde `AppRetailPaymentLink.vue`. |
| `search-flight-ms` | `VUE_APP_API_BASE_URL` + `VUE_APP_FLIGHT_BOX_API_PATH` | `https://dev-api.skyairline.com/farequoting/v1/search/flight` | Reconstruye itinerarios y fares para emitir eventos legacy de carrito cuando el canal no es `EPL_GROUP` ni `EPL_RETAIL_GROUP`. |
| Butter CMS | dependencia `@sky/util-butter-cms` | configuracion externa al paquete | Carga el diccionario remoto `payment-link-idiomas`. |

---

## Variables de entorno

```text
VUE_APP_API_GATEWAY_ADDRESS                  # base Wallet API
VUE_APP_X_API_KEY                            # API key Wallet
VUE_APP_BASE_URL                             # redireccion cuando el link expira o falla el flujo retail
VUE_APP_IS_QA_URL                            # base para success_url por defecto
VUE_APP_CORPO_BASE_URL                       # base del portal empresas
VUE_APP_API_BASE_URL                         # APIM para business-users/business-login/search-flight
VUE_APP_BUSINESS_USER_DATA_PATH              # path de datos usuario corporativo
VUE_APP_BUSINESS_USER_OCP_APIM_SUBSCRIPTION_KEY
VUE_APP_BUSINESS_LOGIN_AUTH_ME_PATH
VUE_APP_BUSINESS_LOGIN_OCP_APIM_SUBSCRIPTION_KEY
VUE_APP_FLIGHT_BOX_API_PATH
VUE_APP_FLIGHT_BOX_API_OCP_APIM_SUBSCRIPTION_KEY
VUE_APP_FLIGHT_BOX_API_AUTHORIZATION
VUE_APP_FLIGHT_BOX_API_X_API_KEY
VUE_APP_BUSINESS_SSO_COOKIE_NAME             # `_sgqt_`
KOUNT_CLIENT_ID                              # presente en env, no usado en el codigo revisado
```

---

## Estructura principal

```text
src/
|-- main.ts                         # lifecycles single-spa y Pinia/i18n
|-- AppRetailPaymentLink.vue         # orquesta carga del link, login corporativo, montos y payor
|-- store/index.ts                   # estado Pinia de reserva, responsable, canal y carrito temporal
|-- api/
|   |-- api-wallet.request.ts        # Wallet link/order
|   |-- business-profile.request.ts  # business-users
|   |-- business-login.request.ts    # business-login
|   `-- search-flight.request.ts     # search-flight-ms por APIM
|-- components/generals/
|   |-- SkyReservation/              # formulario de responsable y armado de payor
|   |-- SkyHeader/                   # resumen de vuelo/reserva
|   |-- SkyPassengersInfo/           # pasajeros de reserva
|   `-- LoginDrawer.vue              # advertencia por home market distinto
|-- components/purchase-details/     # resumen de descuentos/montos
`-- utils/emitShoppingCartEvent.ts   # CustomEvents legacy para carrito/flight-box
```

---

## CustomEvents

| Evento | Cuando se emite | Payload |
|--------|-----------------|---------|
| `changeAmounts` | Lo escucha el MFE para refrescar descuentos desde `util-payment-management-store`. | Sin payload; vuelve a leer `$paymentLink.getAmounts()`. |
| `SEARCH_FLIGHT` | Despues de buscar vuelos cuando se arma carrito temporal para canales no `EPL_*`. | `flightType`, origen/destino, pasajeros y fechas. |
| `selectflight` | Despues de mapear ida y, si aplica, regreso. | `{ segmentInfo: { segments, fare } }` con la fare elegida desde `search-flight-ms`. |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant ROOT as payment-link root-config
    participant MFE as app-retail-payment-link
    participant WAL as Wallet API
    participant BUS as business-users
    participant SFM as search-flight-ms
    participant STORE as util-payment-management-store
    participant PAY as app-retail-payment-process

    ROOT->>MFE: monta MFE con currentPaymentLinkURL
    MFE->>MFE: valida unixTimeLimit del ultimo segmento del URL
    MFE->>WAL: POST /wallet/link/get-by-url { link }
    WAL-->>MFE: metadata de reserva, canal, stage, amount, payment_id
    alt canal no EPL_GROUP/EPL_RETAIL_GROUP
        MFE->>SFM: POST /farequoting/v1/search/flight?stage=IS
        MFE-->>ROOT: CustomEvent SEARCH_FLIGHT/selectflight
    end
    alt stage distinto de IS/WEB-IS
        MFE->>WAL: GET /wallet/order/:pnr
    end
    alt corporate con usuario logueado
        MFE->>BUS: GET business/users/user/data con token
        BUS-->>MFE: datos usuario
    end
    MFE->>STORE: set paymentId, stage, channel, amount, success_url, payor
    PAY->>STORE: lee contexto para ejecutar el cobro
```

---

## Setup local

```bash
npm install
npm run serve
npm run test:unit
npm run lint
```

Variables: ver `<workspace>/app-retail-payment-link/.env.qa`.

---

## Notas especiales

- **El README es template**: no describe el contrato real del MFE.
- **Canales corporativos cambian el flujo**: `CORPORATE`, `GROUPS`, `STATEPORTAL` y `EPL_GROUP` activan ramas de login/payor distintas; `EPL_RETAIL_GROUP` se trata como grupo retail.
- **El formulario de responsable solo bloquea en IS**: `saveAndContinue()` exige formulario valido cuando `stage` es `IS`; para otros stages se precarga contacto desde Wallet order y puede dejar campos deshabilitados segun datos existentes.
- **Carrito temporal**: el store mantiene una seccion marcada como `TO DO` para montos y eventos de carrito, aun siendo parte del flujo actual de visualizacion.

---

## Problemas detectados

| Prioridad | Problema | Ubicacion | Sugerencia |
|-----------|----------|-----------|------------|
| Alta | `.env.qa`, `.env.stage` y `.env.production` exponen API keys/APIM subscription keys en archivos del repo. | `<workspace>/app-retail-payment-link/.env.qa` | Mover secretos a config segura y dejar solo referencias publicas necesarias para build. |
| Media | `failed_url` queda hardcodeado a `https://initial-sale-qa.skyairline.com/es/chile/error` incluso fuera de QA. | `src/components/generals/SkyReservation/useSkyReservation.ts` | Derivar desde env por ambiente como se hace con `success_url`. |
| Media | `KOUNT_CLIENT_ID` existe en env y `@kount/kount-web-client-sdk` esta instalado, pero no se encontro uso en el codigo revisado. | `.env.*`, `package.json` | Confirmar si fraude Kount fue removido o falta inicializacion. |
| Baja | `business-login.request.ts` define `getBusinessSessionLogin`, pero el flujo principal usa cookie/token y `business-users`; no se encontro llamada. | `src/api/business-login.request.ts` | Eliminar si es deuda muerta o documentar el consumidor esperado. |

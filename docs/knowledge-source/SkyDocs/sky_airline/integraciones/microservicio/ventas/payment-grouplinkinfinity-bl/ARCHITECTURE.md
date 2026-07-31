# payment-grouplinkinfinity-bl
> Versión: 1.3.0 | Última actualización: 01-05-2026

Servicio de generación de links de pago para ventas grupales y retail grupal. Valida un token emitido
por autorización de pagos, construye la URL pública de pago con expiración y registra tanto el pago
como el link en Wallet CRUD para que el frontend de Payment Link pueda cobrar la reserva.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posición en el sistema

- **Me llaman**: clientes autorizados por `payment-authorization-ms` que crean links vía `POST /v1/payment-link`.
- **Llamo a**: `payment-authorization-ms` para decodificar/validar el access token y `sky-ms-crud-wallet` para crear `Payment` y `Link`.
- **Downstream de mí**: `payment-link` frontend, porque la URL generada apunta a `https://payment-link-qa.skyairline.com/.../reservation/<expiration>`.
- **Storage real**: no tiene base propia; persiste todo en `sky-ms-crud-wallet`.

---


---

## Stack

- Runtime: Node.js 22 + NestJS 10.4.15
- HTTP server: NestJS REST
- HTTP clients: `@nestjs/axios` / Axios
- Auth: guard propio contra `payment-authorization-ms`
- Config externa: `@skyairline/lib-microservice-core` + `ConfigurationScheduleModule`
- Base de datos: no tiene persistencia local
- Mensajería: no usa Rabbit/Kafka en código de aplicación
- Puerto local: `3000` en `npm run start:dev`

---

## Contrato HTTP

| Método | Ruta | Headers | Caso de uso |
|--------|------|---------|-------------|
| `POST` | `/v1/payment-link` | `Authorization` y `access-key` en runtime; Swagger declara `Access-token` | Valida token de payment authorization, crea pago y link en `sky-ms-crud-wallet`, y responde la URL pública. |

### Body principal

| Campo | Uso |
|-------|-----|
| `pnr` | Reserva asociada al cobro. |
| `hm` | Homemarket; se traduce con `hmDictionary` a idioma, path y código (`CL`, `PE`, `AR`, `BR`, `US`, `PR`). |
| `currency`, `amount`, `taxes`, `stage` | Datos económicos enviados a Wallet CRUD. |
| `channel` | `EPL_GROUP` para corporate/group con `businessId`; `EPL_RETAIL_GROUP` para retail grupal sin `businessId`. |
| `redirection_url` | URL a persistir para redirección posterior. |
| `reservation_info.flights[]` | Se transforma a `metadata.flightSegments` para post pago/fraude. |
| `reservation_info.passengers[]` | Se persiste como `metadata.flightPassengers`; si falta, el interactor usa pasajero dummy. |
| `reservation_info.payor` | El controller lo exige para `EPL_RETAIL_GROUP`, pero el payload a Wallet usa `body.payor`, no este campo. |

---

## Flujo Principal

```mermaid
sequenceDiagram
    participant Caller as Cliente autorizado
    participant BL as payment-grouplinkinfinity-bl
    participant PA as payment-authorization-ms
    participant CRUD as sky-ms-crud-wallet
    participant FE as payment-link

    Caller->>BL: POST /v1/payment-link (Authorization, access-key, body)
    BL->>PA: GET /access_token/decode
    PA-->>BL: businessId, paymentId, amount, currency, exp
    BL->>BL: Valida reglas EPL_GROUP/EPL_RETAIL_GROUP
    BL->>BL: Genera URL payment-link con expirationUnixTime
    BL->>CRUD: POST /payment/create
    CRUD-->>BL: Payment _id
    BL->>CRUD: POST /link/create
    CRUD-->>BL: Link creado
    BL-->>Caller: { url }
    Caller->>FE: Navega a URL generada
```

---

## Reglas de Negocio

- `EPL_GROUP` requiere `businessId` en el token decodificado por `payment-authorization-ms`.
- `EPL_RETAIL_GROUP` rechaza el request si el token trae `businessId`.
- `EPL_RETAIL_GROUP` exige `reservation_info.payor` en el controller.
- El link corporate usa `/<lang>/<path>/corpo/reservation/<expiration>?isCorpo=true`.
- El link retail grupal usa `/<lang>/<path>/reservation/<expiration>`.
- La expiración se calcula como `Date.now()/1000 + life_in_seconds`; en QA `life_in_seconds` es `3600`.

---

## Dependencias HTTP

| Servicio | URL QA | Endpoint | Uso |
|----------|--------|----------|-----|
| `payment-authorization-ms` | `https://payment-authorization-ms-qa.skyairline.com` | `GET /access_token/decode` | Valida `Authorization` + `access-key` y entrega `businessId`, `paymentId`, `amount`, `currency`, `iat`, `exp`. |
| `sky-ms-crud-wallet` | `http://sky-ms-crud-wallet-auto-deploy.sky-ms-crud-wallet.svc.cluster.local:5090` | `POST /payment/create` | Crea el pago con `registry_id=paymentId`, `status=PENDING`, `faresTaxes`, metadata de vuelos/pasajeros y link. |
| `sky-ms-crud-wallet` | `http://sky-ms-crud-wallet-auto-deploy.sky-ms-crud-wallet.svc.cluster.local:5090` | `POST /link/create` | Registra el link asociado al pago creado, PNR, monto, canal, stage y redirección. |
| `payment-link` | `https://payment-link-qa.skyairline.com` | URL pública generada | Pantalla a la que se dirige el usuario para pagar. |

---

## Payloads hacia Wallet CRUD

### `POST /payment/create`

- Copia el body original.
- Agrega `status: PENDING`.
- Usa `registry_id` desde `decodedTokenBody.paymentId`.
- Convierte `taxes` a `faresTaxes`.
- Convierte `hm` a `home_market`.
- Guarda `metadata.flightSegments` con `departureDateTime`, `departureAirport`, `arrivalDateTime`, `arrivalAirport`, `flightNumber`.
- Guarda `metadata.flightPassengers` desde `reservation_info.passengers` o un pasajero dummy.
- Guarda `metadata.link` con la URL generada.

### `POST /link/create`

- Persiste `pnr`, `home_market`, `user: infinity_api`, `amount`, `currency`, `link`, `stage`, `channel`, `redirection_url`.
- Guarda `metadata.payment_id` con el `_id` retornado por `payment/create`.
- Copia `metadata.reservation_info` desde el request original.

---

## Configuración QA Relevante

| Config | Valor QA |
|--------|----------|
| `base_domain` | `https://payment-link-qa.skyairline.com` |
| `life_in_seconds` | `3600` |
| `clients.http.payment_authorization.uri` | `https://payment-authorization-ms-qa.skyairline.com` |
| `clients.http.payment_authorization.endpoints.decode_access_token` | `/access_token/decode` |
| `clients.http.crud_wallet.uri` | `http://sky-ms-crud-wallet-auto-deploy.sky-ms-crud-wallet.svc.cluster.local:5090` |
| `clients.http.crud_wallet.endpoints.create_payment` | `/payment/create` |
| `clients.http.crud_wallet.endpoints.create_link` | `/link/create` |

---

## Datos y Persistencia

- No hay schemas, gateways ni conexión Mongo local.
- `sky-ms-crud-wallet` es el dueño real de las colecciones donde quedan pagos y links.
- El `paymentId` de `payment-authorization-ms` se conserva como `registry_id`; el `_id` creado por CRUD se usa luego como `metadata.payment_id` del link.

---

## Notas Especiales y Riesgos Detectados

| Severidad | Nota | Evidencia | Recomendación |
|-----------|------|-----------|---------------|
| Alta | Swagger documenta header `Access-token`, pero el guard lee `access-key` y el mensaje de error dice `access-token header is required`. | `payment-link.controller.ts`, `payment-auth.guard.ts` | Unificar contrato público y runtime; hoy un integrador puede enviar el header documentado y fallar. |
| Alta | El token decodificado trae `amount` y `currency`, pero el interactor no los compara contra `body.amount`/`body.currency`. | `PaymentAuthAccessTokenResponse`, `CreatePaymentLinkInteractor.execute` | Validar monto/moneda contra el token para evitar links con valores distintos al registro autorizado. |
| Media | Para `EPL_RETAIL_GROUP`, el controller exige `reservation_info.payor`, pero `formatPaymentBody` usa `body.payor` y puede persistir payor dummy. | `payment-link.controller.ts`, `formatPaymentBody` | Alinear el DTO: usar `reservation_info.payor`, mover `payor` al nivel correcto o mapear explícitamente. |
| Media | Se loguean body completo y token decodificado; pueden contener PNR, pasajeros, email y datos de negocio. | `CreatePaymentLinkInteractor.execute`, `PaymentAuthGuard` | Enmascarar PII y evitar imprimir el token body completo. |
| Media | Si `sky-ms-crud-wallet` crea el pago pero falla `link/create`, no hay rollback ni marca compensatoria. | `CreatePaymentLinkInteractor.execute` | Definir compensación o endpoint idempotente para evitar pagos huérfanos sin link. |

---

## Lecturas Realizadas

- `README.md`: plantilla GitLab sin información operacional.
- `configuration-qa-k8s/payment-grouplinkinfinity-bl.yml`: dominio, TTL y clientes HTTP reales.
- Controller: `payment-link.controller.ts`.
- Guard/decorator: `PaymentAuthGuard`, `DecodedToken`.
- Interactor: `CreatePaymentLinkInteractor`.
- DTOs: request/response user-interface y application-core.
- Clientes HTTP: `PaymentAuthorizationMSClient`, `CrudWalletMSClient`.
- Docs relacionados: `sky-ms-crud-wallet`, `sky-ms-wallet-bo`, `wallet-credit-line-bl`.

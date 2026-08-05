# reservation-capture-ms
> Versión: 1.1.1 | Última actualización: 04-05-2026

Servicio que recupera en Sabre DC una reserva por PNR para el flujo BNPL/captura. Devuelve el detalle de la reserva y propaga el contexto de sesion de Sabre para que `booking-management` pueda validar el monto real antes de continuar con la emision o ajuste de pagos.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posición en el sistema

- **Me llaman**: `booking-management` (HTTP `POST /v1/reservation-capture`, cliente `ReservationCaptureClient`)
- **Llamo a**: Sabre DC (HTTP `GET /v4/dc/pnr/bnpl`)
- **Downstream funcional**: `booking-management` usa el `priceBreakdown` capturado para validar/ajustar `purchaseDetails.paymentDetails`

---


---

## Stack

- Runtime: Node.js + NestJS 9.4.0
- HTTP: `@skyairline/sabre-session-manager-client`, `@nestjs/axios` instalado
- Auth: `@skyairline/lib-auth` 3.1.1 con `AuthCloudGuard` global
- Config: `@skyairline/lib-microservice-core` 2.5.0, application config `reservation-capture-ms`
- Base de datos: `MongooseModule.forFeature([])` sin schemas; no hay persistencia propia
- Puerto local: `3000` en `npm run start:dev`

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `ReservationCaptureInteractor` | `POST /v1/reservation-capture` | Envia PNR y JIPCC a Sabre DC, normaliza respuesta/error y devuelve la reserva capturada. |

---

## HTTP API

**Base path**: `/v1/reservation-capture`

| Método | Endpoint | Auth | Descripción |
|--------|----------|------|-------------|
| `POST` | `/v1/reservation-capture` | `AuthCloudGuard` global; no declara scope local | Captura/recupera una reserva BNPL por `pnr` y devuelve los datos de Sabre. |

Headers requeridos:

```text
x-client-id    # caller; booking-management usa booking-management
jipcc          # enum local: H2DC | H8DC
```

Body:

```json
{
  "pnr": "ABC123"
}
```

El controller copia `jipcc` desde headers al payload antes de llamar al interactor.

---

## Dependencias externas (HTTP)

| Servicio | Config key URL | URL en QA | Cuándo lo llama |
|----------|----------------|-----------|-----------------|
| Sabre DC | `clients.sabre.url` | `https://dc-cert.skyairline.com` | Cliente unico del servicio. |
| Sabre DC BNPL PNR | `clients.sabre.reservation_capture.endpoint` | `/v4/dc/pnr/bnpl` | Cada `POST /v1/reservation-capture`, con query params `pnr` y `jipcc`. |

Caller configurado en QA:

| Caller | URL QA | Endpoint | Headers configurados |
|--------|--------|----------|----------------------|
| `booking-management` | `http://reservation-capture-ms-auto-deploy.reservation-capture-ms.svc.cluster.local:3000` | `/v1/reservation-capture` | `x-client-id: booking-management`, `jipcc: H2DC`, `x-api-key`, `authorization` |

---

## Variables de entorno y config

```text
PORT                                      # puerto HTTP
APPLICATION_CONFIG_SERVER                 # config-server usado por lib-microservice-core
APPLICATION_ENV                           # ambiente
clients.sabre.url                         # base URL Sabre DC
clients.sabre.reservation_capture.endpoint
clients.sabre.reservation_capture.exceptions
```

`HttpConfiguration` fija `timeout: 150000` y `maxRedirects: 5` en codigo, no desde config remota.

---

## Flujo principal

```mermaid
sequenceDiagram
    participant BKG as booking-management
    participant CAP as reservation-capture-ms
    participant SAB as Sabre DC

    BKG->>CAP: POST /v1/reservation-capture { pnr } + jipcc H2DC
    CAP->>CAP: valida pnr de 6 alfanumericos y jipcc H2DC/H8DC
    CAP->>SAB: GET /v4/dc/pnr/bnpl?pnr=<pnr>&jipcc=<jipcc>
    SAB-->>CAP: PNR BNPL + priceBreakdown + x-session-context-id
    CAP-->>BKG: data PNR, header x-session-context-id
    BKG->>BKG: usa pnr.priceBreakdown para validar/ajustar paymentDetails
```

En timeout `ECONNABORTED`, el cliente reintenta mientras `numOfAttempts <= 5`; con el valor inicial `0`, puede hacer hasta seis reintentos despues del primer intento.

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/reservation-capture-ms.yml`.

---

## Notas especiales

- El README local es el template inicial de GitLab; la descripcion real sale de codigo y YAML.
- La respuesta interna incluye `xSessionContextId`; el interceptor lo mueve a header HTTP `x-session-context-id` y elimina el campo del body.
- `booking-management` lee `pnr.priceBreakdown` de la respuesta para comparar monto Sabre contra `purchaseDetails.totalAmount` y `paymentDetails`.

---

## Problemas detectados

| Prioridad | Problema | Ubicación | Sugerencia |
|-----------|----------|-----------|------------|
| Alta | El cliente lee `result.headers['X-session-context-id']`; Axios suele normalizar headers en minuscula, por lo que el interceptor puede recibir `xSessionContextId` indefinido y no propagar el contexto a `booking-management`. | `src/microservice/infraestructure/microservice-clients/http/sabre/client/sabre.client.ts`, `src/microservice/user-interface/interceptors/response.interceptor.ts` | Leer ambas variantes o normalizar headers antes de construir la respuesta. |
| Alta | En el `catch` se usa `error.response.data` y `error.response.status` sin validar existencia; errores internos como `unassigned ENDPOINT` o fallas sin response pueden romper el manejo de error. | `src/microservice/infraestructure/microservice-clients/http/sabre/client/sabre.client.ts` | Agregar fallback seguro para errores sin `response`. |
| Media | No hay scope declarado en el controller; queda solo `AuthCloudGuard` global. | `src/microservice/user-interface/controllers/reservation-capture.controller.ts` | Declarar scope operativo o documentar que la autorizacion vive en el guard global/config. |
| Media | Se loguean headers de request/response y data completa de error de Sabre. | `src/microservice/infraestructure/microservice-clients/http/sabre/client/sabre.client.ts` | Enmascarar credenciales, session context y payload sensible. |
| Baja | `PersistenceModule` registra `MongooseModule.forFeature([])` sin schemas. | `src/microservice/infraestructure/persistence/persistence.module.ts` | Remover persistencia vacia si el servicio es stateless. |

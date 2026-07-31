# add-passenger-detail-ms
> Version: 1.4.0 | Ultima actualizacion: 05-05-2026

Servicio que completa o actualiza la informacion de pasajeros en Sabre durante flujos de reserva. Su responsabilidad principal es traducir los datos de pasajeros/contacto que vienen desde booking o contactabilidad al contrato de Sabre DC, reutilizando el contexto de sesion Sabre que llega por headers.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posicion en el sistema

- **Me llaman**: `booking-management` (HTTP `POST /v1/passengers-detail`), `contactability-bl` (HTTP `POST /v1/update-passengers`), `bookings-management-subscriber-ms` (configura `update_passengers` como paso de proceso)
- **Llamo a**: Sabre Digital Connect (HTTP `POST /dc/passengers` y `POST /dc/pnr/passengers`)

---


---

## Stack

- Runtime: Node.js 18 + NestJS 9.4.0
- Base de datos: MongoDB configurado por `PersistenceConfiguration`, sin schemas/gateways locales detectados
- Mensajeria: sin consumers/publishers RabbitMQ en el repo; `repo-detect` detecta `@nestjs/microservices/kafkajs` por dependencias, pero no hay handlers Kafka locales
- Auth: `@skyairline/lib-auth` 3.1.1 como `APP_GUARD`
- Cliente Sabre: `@skyairline/sabre-session-manager-client`
- Puerto local: 3000

---

## Use Cases

| Interactor | Trigger | Descripcion |
|-----------|---------|-------------|
| `CreatePassengersDetailInteractor` | `POST /v1/passengers-detail` | Limpia campos no aceptados por Sabre, elimina `documentInfo` por pasajero y delega la creacion/actualizacion de detalle de pasajeros en Sabre DC. |
| `UpdatePassengersInteractor` | `POST /v1/update-passengers` | Actualiza pasajeros de un PNR existente usando Sabre DC `/dc/pnr/passengers`, manteniendo el `x-session-context-id` recibido. |

---

## HTTP API

| Metodo | Endpoint | Auth | Descripcion |
|--------|----------|------|-------------|
| `POST` | `/v1/passengers-detail` | `AuthCloudGuard` global + scope `read:add-pax` | Recibe pasajeros y contacto para completar el detalle de pasajeros en Sabre. Responde con el payload Sabre o traduce errores Sabre a `400`, `404` o `460`. |
| `POST` | `/v1/update-passengers` | `AuthCloudGuard` global, sin scope explicito en controller | Actualiza datos de pasajeros para un PNR recibido en body. Propaga errores Sabre como `400`. |

### Payloads principales

- `POST /v1/passengers-detail`: `{ passengers[], contact }`; cada pasajero incluye `passengerDetails`, `passengerInfo`, `visaInfo`, `documentInfo` y preferencias opcionales como SSR o frequent flyer.
- `POST /v1/update-passengers`: `{ pnr, passengers[] }`; cada pasajero incluye `passengerIndex`, `passengerDetails` y `passengerInfo`.
- Headers criticos: `x-session-context-id` para reutilizar sesion Sabre; `x-client-id` solo se propaga en `/v1/passengers-detail`.

---

## Dependencias externas (HTTP)

| Servicio | Config key URL | URL en QA | Cuando lo llama |
|----------|----------------|-----------|-----------------|
| Sabre DC | `CLIENTS.SABRE.URL` | `https://dc-cert.skyairline.com/v4` | Base URL para ambas operaciones contra pasajeros. |
| Sabre DC passengers | `CLIENTS.SABRE.PASSENGER_DETAIL.ENDPOINT` | `/dc/passengers` | Al crear/completar pasajeros en el flujo de booking. |
| Sabre DC PNR passengers | `SABRE_PNR_UPDATE_PASSENGERS_ENDPOINT` | `/dc/pnr/passengers` | Al actualizar pasajeros de un PNR existente. |

El YAML QA no esta nombrado como el repo: las claves consumidas por `add-passenger-detail-ms` estan en `configuration-qa-k8s/passenger-detail-ms.yml`.

---

## Variables de entorno

```text
APPLICATION_CONFIG_SERVER  # URL del config-server usado por lib-microservice-core
APPLICATION_ENV            # ambiente logico de configuracion
PORT                       # puerto HTTP, 3000 en start:dev
MONGO_URI                  # configurado pero sin uso de colecciones locales
MONGO_USERNAME
MONGO_PASSWORD
HTTPCLIENT_TIMEOUT
HTTPCLIENT_MAXREDIRECTS
```

---

## Flujo principal

```mermaid
sequenceDiagram
    participant BKG as booking-management
    participant ADD as add-passenger-detail-ms
    participant SDC as Sabre DC

    BKG->>ADD: POST /v1/passengers-detail { passengers, contact }
    ADD->>ADD: valida DTOs y remueve documentInfo/orderManager/firstName/lastName no enviados a Sabre
    ADD->>SDC: POST /dc/passengers?jipcc=H2DC con x-session-context-id
    SDC-->>ADD: passengers/contact actualizados o error Sabre
    ADD-->>BKG: respuesta Sabre o error HTTP normalizado
```

```mermaid
sequenceDiagram
    participant CT as contactability-bl
    participant ADD as add-passenger-detail-ms
    participant SDC as Sabre DC

    CT->>ADD: POST /v1/update-passengers { pnr, passengers[] }
    ADD->>SDC: POST /dc/pnr/passengers?jipcc=H2DC&pnr=<pnr>
    SDC-->>ADD: pasajeros actualizados
    ADD-->>CT: { data: respuesta Sabre }
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/passenger-detail-ms.yml`.

---

## Notas especiales

- El nombre operativo de configuracion es `passenger-detail-ms`, aunque el repo y el deployment consumido por otros servicios se llaman `add-passenger-detail-ms`.
- El servicio configura MongoDB, pero en el codigo actual no existen schemas ni gateways; la conexion parece heredada del arquetipo.
- `POST /v1/update-passengers` fija `x-client-id: add-passenger-details-ms` al llamar Sabre en lugar de propagar el caller original.

---

## Problemas detectados

| Prioridad | Problema | Ubicacion | Sugerencia |
|-----------|----------|-----------|------------|
| Media | `validateRequest` captura y descarta excepciones; una validacion manual fallida puede no cortar el request. | `passengers-detail.controller.ts` | Eliminar el `catch` vacio o relanzar `BadRequestException`. |
| Media | `CreatePassengersDetailInteractor` elimina `documentInfo` de cada pasajero antes de llamar Sabre, aunque el DTO lo exige en entrada. | `create-passengers-detail.interactor.ts` | Documentar la razon contractual o separar DTO de entrada interna vs DTO Sabre. |
| Media | El manejo de errores de `/v1/update-passengers` asume siempre `error.response.data.details`; si el error no viene de Axios/Sabre puede lanzar otro error. | `update-passengers.controller.ts` | Usar guards defensivos antes de leer `error.response`. |
| Baja | Se loguea el error completo de Sabre y la URI construida. | `sabre.client.ts`, `sabre-pnr.client.ts` | Sanitizar logs de payloads/headers cuando haya PII o contexto Sabre. |

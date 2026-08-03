# account-external-registration-bl
> Versión: 1.1.0 | Última actualización: 07-07-2026

Sincroniza las **cuentas de fidelización (loyalty)** de Sky con los sistemas
externos. Cuando se crea una cuenta, da de alta al pasajero como socio del programa
de viajero frecuente en **Sabre (GDS)** y en `sky-loyalty-ms`, obteniendo su FFN y
su cuenta Travel Bank. También actualiza y "borra" (anonimiza) esos perfiles.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `accounts-ms` (HTTP `POST /account/external/loyalty`), bus RabbitMQ (`LYT-AccountManagement` / `AccountManagement.accountCreation`)
- **Llamo a**: Sabre Web Services (SOAP), `sky-loyalty-ms` (HTTP)
- Ver [flujo-autenticacion.md](../../../../flujos/flujo-autenticacion.md)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colecciones `loyaltyAccounts`, `errors`
- Mensajería: `@golevelup/nestjs-rabbitmq` (subscriber + publisher)
- Integración: Sabre Web Services (SOAP — `sabre.client`, `soapRequests`)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `create` | RabbitMQ `AccountManagement.accountCreation` + `POST /account/external/loyalty` | Alta socio en Sabre + loyalty-ms, guarda mapping, publica evento |
| `read` | `GET v1/` | Lee el registro loyalty por token |
| `update` | `PUT v1/` | Actualiza el perfil (endpoint sin nombrar — TODO) |
| `delete` | `POST /account/external/loyalty/delete` | Anonimiza/borra el perfil en Sabre y DB local |

---

## HTTP API

| Método | Endpoint | Scope |
|--------|----------|-------|
| `POST` | `/account/external/loyalty` | `account:create` |
| `POST` | `/account/external/loyalty/delete` | `account:delete` |
| `GET`  | `/v1/` | (comentado) |
| `PUT`  | `/v1/` | `user:update` (endpoint sin nombre — TODO) |

---

## RabbitMQ

### Consume
| Queue | Exchange | Routing Key | Handler |
|-------|----------|-------------|---------|
| `LYT-AccountCreation` | `LYT-AccountManagement` (topic) | `AccountManagement.accountCreation` | `registration.subscriber` → `create` |

### Publica
| Exchange | Routing Key | Cuándo |
|----------|-------------|--------|
| `LYT-AccountManagement` | `UserManagement.userCreated` / `userUpdated` | Tras crear/actualizar el socio |

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `loyaltyAccounts` | Mapping cuenta Sky ↔ socio loyalty/Sabre (`accountId`, `lytId`, `ffn`, `travelBankAccountNumber`) |
| `errors` | Cola de reintentos ante fallo del alta |

---

## Dependencias externas

| Servicio | Config key URL | Valor QA | Uso |
|----------|----------------|----------|-----|
| `sky-loyalty-ms` | `LOYALTY_MS_URL` | `http://sky-loyalty-ms-auto-deploy...:3000` | Alta/actualización de socio |
| Sabre WS (SOAP) | `SABRE_WEB_SERVICES_URL` | `https://webservices.cert.platform.sabre.com/H2` | Perfil + Travel Bank |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant ACC as accounts-ms
    participant BUS as RabbitMQ (LYT-AccountManagement)
    participant REG as account-external-registration-bl
    participant SAB as Sabre WS (SOAP)
    participant LYT as sky-loyalty-ms

    ACC->>BUS: AccountManagement.accountCreation
    BUS->>REG: LYT-AccountCreation
    REG->>SAB: createSession + createProfile + addTravelBank
    REG->>LYT: alta socio (FFN)
    REG->>REG: guarda loyaltyAccounts
    REG->>BUS: UserManagement.userCreated
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/account-external-registration-bl-qa.yml`

---

## Problemas detectados

| Prioridad | Problema | Ubicación | Sugerencia |
|-----------|----------|-----------|------------|
| Media | Endpoints `PUT v1/`/`GET v1/` sin ruta/nombre y scope comentado (`//TODO`) | `user-interface/controllers/registration.controller.ts` | Definir rutas y activar guards |

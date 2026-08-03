# wallet-deuna-il
> Versión: 1.0.1 | Última actualización: 07-07-2026

**Capa de integración (IL) con DEUNA**, la pasarela de pago/checkout. Traduce las
órdenes de compra de Sky al formato que espera DEUNA, crea la orden en su
plataforma, permite consultarla y actualizarla, y devuelve el token de checkout
con el que el cliente completa el pago. Aísla al resto del ecosistema de los
detalles del API de DEUNA (autenticación por API keys, formato de orden aérea,
usuarios guest, webhooks).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `sky-ms-wallet` / flujo de checkout (HTTP `order/*`)
- **Llamo a**: DEUNA (HTTP — `/merchants/orders`, `/users/login`)
- **Webhook**: DEUNA notifica a `https://wallet-qa.skyairline.com` (dominio wallet) el estado del pago
- **Config url del wallet**: `sky-ms-wallet` (`http://sky-ms-wallet-auto-deploy...svc.cluster.local:3000`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — DB `checkout_service_qa_db` (cluster compartido con checkout)
- Mensajería: `@golevelup/nestjs-rabbitmq` (declarado; sin subscribers/publishers activos aún)
- Cache: `@nestjs/cache-manager`
- Auth: `@skyairline/lib-auth`, `@nestjs/jwt`
- HTTP client: `@nestjs/axios`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `CreateOrderInteractor` | `POST /order` | Crea la orden de checkout en DEUNA y devuelve el token |
| `SearchOrderInteractor` | `GET /order/:orderToken` | Consulta el estado de la orden en DEUNA |
| `UpdateOrderInteractor` | `PUT /order/:orderToken` | Actualiza la orden en DEUNA |

---

## HTTP API

**Base path**: `/order`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/order` | Crear orden de checkout (DEUNA) → token |
| `GET`  | `/order/:orderToken` | Consultar orden por token |
| `PUT`  | `/order/:orderToken` | Actualizar orden por token |

---

## Base de datos MongoDB

DB QA: `checkout_service_qa_db` (cluster compartido). Persiste las órdenes de checkout gestionadas contra DEUNA.

---

## Dependencias externas (HTTP)

| Servicio | Config key | Valor QA | Cuándo lo llama |
|----------|-----------|----------|-----------------|
| DEUNA (crear orden) | `DEUNA_API_BASE_URL` + `/merchants/orders` | `https://api.sandbox.deuna.io` | `createOrder` (auth `DEUNA_API_PRIVATE_KEY`) |
| DEUNA (users login) | `DEUNA_API_USERS_LOGIN_PATH` (`/users/login`) | — | Alta de usuario guest |
| `sky-ms-wallet` | (config `url`) | `http://sky-ms-wallet-auto-deploy...:3000` | Coordinación con el wallet |

**Config DEUNA (QA):** `orderType: AIRLINE_ORDER`, `orderExpirationMinutes: 16`, `webhookUrl: https://wallet-qa.skyairline.com`. API keys: `DEUNA_API_PRIVATE_KEY` (privada) y `DEUNA_API_PUBLIC_KEY` (pública).

---

## Flujo principal

```mermaid
sequenceDiagram
    participant WAL as sky-ms-wallet / checkout
    participant DIL as wallet-deuna-il
    participant DEU as DEUNA (api.sandbox.deuna.io)
    participant DB as MongoDB (checkout_service_qa_db)

    WAL->>DIL: POST /order (datos de la compra)
    DIL->>DIL: mapea a orden DEUNA (AIRLINE_ORDER)
    DIL->>DEU: POST /merchants/orders
    alt orden ya existe (409)
        DEU-->>DIL: token existente
    else
        DEU-->>DIL: nuevo token
    end
    DIL->>DB: persiste la orden
    DIL-->>WAL: { token } (checkout)
    DEU-->>WAL: webhook estado de pago (wallet-qa.skyairline.com)
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-deuna-il.yml`

---

## Notas especiales

- **IL = Integration Layer**: su único propósito es aislar el API de DEUNA; no tiene lógica de negocio de pago propia.
- Maneja el caso **409 (orden ya existe)** reutilizando el token existente en vez de fallar — idempotencia frente a reintentos.
- Trae `jsonplaceholder.client.ts` (cliente de prueba/scaffold) — candidato a eliminar.
- Expiración de orden corta (16 min): el token de checkout caduca rápido.

---

## Problemas detectados

| Prioridad | Problema | Ubicación | Sugerencia |
|-----------|----------|-----------|------------|
| Baja | Cliente de scaffolding `jsonplaceholder.client.ts` en el código | `infraestructure/microservice-clients/` | Eliminar |
| Baja | `@golevelup/nestjs-rabbitmq` declarado pero sin consumers/publishers | `package.json` | Quitar dependencia o implementar la mensajería prevista |

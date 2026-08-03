# identity-tracking-bl
> Versión: 1.0.1 | Última actualización: 07-07-2026

Servicio de **identidad unificada y tracking** de usuarios. Reconcilia la
identidad de un visitante desde que es anónimo hasta que se convierte en cliente
identificado, construyendo un perfil unificado (unified profile), y lo sincroniza
con **Insider** (plataforma de personalización/marketing) para alimentar
campañas y segmentación. Reintenta la sincronización de forma resiliente vía
RabbitMQ con reintentos y DLX.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: frontends de venta / shopping cart (HTTP `POST /v1/tracking/identify`)
- **Llamo a**: Insider (HTTP — API de unificación), `datamart` (HTTP), `person-key-manager-bl` (HTTP)
- **Mensajería interna**: se auto-publica a `identity-tracking-insider-sync-retry-exch` para reintentar sincronizaciones fallidas (patrón retry + DLX)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — comparte cluster con shopping-cart (`shopping-cart-ms-bd-qa`)
- Mensajería: `@golevelup/nestjs-rabbitmq` (publisher + consumer + DLX)
- Auth: `@skyairline/lib-auth`
- HTTP client: `@nestjs/axios`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `IdentifyUserInteractor` | `POST v1/tracking/identify` | Reconcilia identidad anónima → perfil unificado y dispara sync a Insider |

---

## HTTP API

**Base path**: `/v1/tracking`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/tracking/identify` | Identifica al usuario y unifica su perfil |

---

## RabbitMQ

Topología de sincronización con Insider (con reintentos y errores):

| Rol | Exchange | Queue | Routing / uso |
|-----|----------|-------|---------------|
| Consume (retry) | `identity-tracking-insider-sync-exch` | `identity-tracking-insider-sync-queue` | `INSIDER_SYNC` — reprocesa sync a Insider |
| Retry | `identity-tracking-insider-sync-retry-exch` | `identity-tracking-insider-sync-retry-queue` | Reintento con backoff |
| Error / DLX | `identity-tracking-insider-sync-error-exch` | `identity-tracking-insider-sync-error-queue` | Dead-letter de sincronizaciones agotadas |

> El publisher de retry re-encola el mensaje ante fallo del sync; el consumer lo reprocesa. DLX configurado (`x-dead-letter-exchange` / `x-dead-letter-routing-key`).

---

## Base de datos MongoDB

DB QA: `shopping-cart-ms-bd-qa` (cluster compartido)

| Colección | Campos principales | Notas |
|-----------|-------------------|-------|
| `anonymousIdentities` | identificadores de visitante anónimo, `createdAt` | Identidad previa al login |
| `unifiedProfiles` | perfil consolidado, `status?`, `personKeyEnrichment (PersonKeyEnrichment)`, timestamps | Perfil unificado post-identificación |

---

## Dependencias externas (HTTP)

| Servicio | Config key URL | URL en QA | Cuándo lo llama |
|----------|----------------|-----------|-----------------|
| Insider | `insider.base-url` | `https://unification.useinsider.com` | Sincroniza el perfil unificado |
| `datamart` | (config) | — | Enriquecimiento de datos |
| `person-key-manager-bl` | (config) | — | Gestión de person-key |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant FE as Frontend ventas
    participant IT as identity-tracking-bl
    participant DB as MongoDB (unifiedProfiles)
    participant INS as Insider
    participant BUS as RabbitMQ (insider-sync)

    FE->>IT: POST /v1/tracking/identify
    IT->>DB: reconcilia anonymousIdentity → unifiedProfile
    IT->>INS: sincroniza perfil unificado
    alt sync falla
        IT->>BUS: publish insider-sync-retry
        BUS->>IT: reprocesa (consumer)
        IT->>INS: reintenta sync
    end
    IT-->>FE: identidad unificada
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/identity-tracking-bl.yml`

---

## Notas especiales

- Comparte base de datos con `shopping-cart-ms`; el perfil de identidad vive junto al carrito para poder asociar la sesión de compra al usuario.

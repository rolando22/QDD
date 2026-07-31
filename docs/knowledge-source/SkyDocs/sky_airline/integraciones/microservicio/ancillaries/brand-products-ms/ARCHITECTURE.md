# brand-products-ms
> Version: 2.2.1 | Last updated: 23-06-2026

Mantiene el catalogo de productos ancillaries asociados a cada brand comercial y devuelve el bundle vigente para una fecha de compra. Los consumidores lo usan para completar la respuesta de vuelo, carrito o reserva con productos incluidos y excluidos por brand, idioma y vigencia.

---

## Document traceability

- **Generated with**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `unknown-session-model`

---

## Position in the system

- **Called by**: `itinerary-part-detail-bl` (HTTP `POST /v1/products/brand`), `ancillaries-availability` (HTTP `POST /v1/products/brand` via APIM/config), `seats-availability` (HTTP `POST /v1/products/brand` via APIM/config), `purchase-confirmation-mfe` (HTTP `POST /v1/products/brand` via APIM), `initial-sale-registry-management` (HTTP `POST /v1/products/brand`), `wci-bff` (HTTP `POST /v1/products/brand`), `chatbot-bl` (HTTP `POST /v1/products/brand`), `user-reservations-ms` (HTTP `/v1/products/brand`), `sws-integration-ticket-doc-details` (HTTP `POST /v1/products/brand`).
- **I call**: no business HTTP service. It reads and writes MongoDB only.

---


---

## Stack

- Runtime: Node.js + NestJS 9.4.0
- Database: MongoDB via Mongoose 8.23.0
- Messaging: none confirmed in source code
- Auth: `@skyairline/lib-auth` 3.1.8 with `AuthCloudGuard` and `EntraIdGuard`
- Config: `@skyairline/lib-microservice-core` 2.5.2, service key `brand-products-ms`
- Local port: `PORT` from environment

---

## Use Cases

| Interactor | Trigger | Description |
|-----------|---------|-------------|
| `AncillariesMaintainerInteractor` | `POST /v1/products/brand`, `POST /v2/products/brand` | Finds brands by `bookingDate` and optional `brandId`, joins product ids with product descriptions by language, and returns complete brand bundles. |
| `CreateBrandsInteractor` | `POST /v1/products/brand/create`, `POST /v2/products/brand/create` | Creates one or more brand bundle documents, defaulting `excludedProducts` to `[]` and `showUpsellModal` to `false`. |
| `PatchBrandsInteractor` | `PATCH /v1/products/brand`, `PATCH /v2/products/brand` | Updates one brand bundle by Mongo `_id`. |
| `DeleteBrandsInteractor` | `DELETE /v1/products/brand`, `DELETE /v2/products/brand` | Deletes one brand bundle by Mongo `_id`. |
| `CreateProductsInteractor` | `POST /v1/products`, `POST /v2/products` | Creates product catalog entries and reuses one generated `productId` for items with the same `code` in the same request. |
| `PatchProductsInteractor` | `PATCH /v1/products`, `PATCH /v2/products` | Updates one product document by Mongo `_id`. |
| `GetProductsInteractor` | `GET /v1/products`, `GET /v2/products` | Returns one product by `productId` or the complete product catalog. |
| `DeleteProductsInteractor` | `DELETE /v1/products`, `DELETE /v2/products` | Deletes all product documents with a `productId` and removes that id from brand bundle `products[]` inside one Mongo transaction. |

---

## HTTP API

**Base path**: controller has no class-level prefix; endpoints include version in the route.

### v1 AuthCloud scopes

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `POST` | `/v1/products/brand` | `AuthCloudGuard` + `Scopes('read:brand-products-ms')` | Read brand bundles for optional `brandId[]`, `bookingDate` and `language`. |
| `POST` | `/v1/products/brand/create` | `AuthCloudGuard` + `Scopes('write:brand-products-ms')` | Create brand bundle documents. |
| `PATCH` | `/v1/products/brand` | `AuthCloudGuard` + `Scopes('update:brand-products-ms')` | Patch one brand bundle by Mongo `_id`. |
| `DELETE` | `/v1/products/brand?id=<mongoId>` | `AuthCloudGuard` + `Scopes('delete:brand-products-ms')` | Delete one brand bundle. |
| `POST` | `/v1/products` | `AuthCloudGuard` + `Scopes('write:brand-products-ms')` | Create product catalog rows. |
| `PATCH` | `/v1/products` | `AuthCloudGuard` + `Scopes('update:brand-products-ms')` | Patch one product document by Mongo `_id`. |
| `GET` | `/v1/products?id=<productId>` | `AuthCloudGuard` + `Scopes('read:brand-products-ms')` | Get one product by business `productId`; without `id`, returns all products. |
| `DELETE` | `/v1/products?id=<productId>` | `AuthCloudGuard` + `Scopes('delete:brand-products-ms')` | Delete product rows by business `productId` and remove references from brand bundles. |

### v2 EntraID roles

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `POST` | `/v2/products/brand` | `EntraIdGuard` + `Roles('read:brand-products')` | Same read bundle behavior as v1, with role metadata for EntraID SSO. |
| `POST` | `/v2/products/brand/create` | `EntraIdGuard` + `Roles('create:brand-products')` | Create brand bundle documents. |
| `PATCH` | `/v2/products/brand` | `EntraIdGuard` + `Roles('update:brand-products')` | Patch one brand bundle. |
| `DELETE` | `/v2/products/brand?id=<mongoId>` | `EntraIdGuard` + `Roles('delete:brand-products')` | Delete one brand bundle. |
| `POST` | `/v2/products` | `EntraIdGuard` + `Roles('create:brand-products')` | Create product catalog rows. |
| `PATCH` | `/v2/products` | `EntraIdGuard` + `Roles('update:brand-products')` | Patch one product document. |
| `GET` | `/v2/products?id=<productId>` | `EntraIdGuard` + `Roles('read:brand-products')` | Get one product or all products. |
| `DELETE` | `/v2/products?id=<productId>` | `EntraIdGuard` + `Roles('delete:brand-products')` | Delete product rows and detach them from brand bundles. |

---

## MongoDB database

QA config points to database `brand_products_qa_db`. Secret values from YAML and `.env.local` are intentionally not copied here.

| Collection/model | Main fields | Notes |
|------------------|-------------|-------|
| `AncillaryMaintainer` | `brandId`, `brandName`, `language`, `products[]`, `excludedProducts[]`, `validFrom`, `validUntil`, `addedBy`, `showUpsellModal`, `createdAt`, `updatedAt` | Stores brand bundle definitions. Queries filter by `validFrom <= bookingDate`, `validUntil >= bookingDate` and optional `brandId in [...]`. |
| `ProductMaintainer` | `name`, `description`, `code`, `language`, `addedBy`, `productId`, `createdAt`, `updatedAt` | Stores translatable product catalog rows. `productId` is a generated 6-character hex string reused per `code` only inside the create request. |

---

## External dependencies (HTTP)

No outgoing business HTTP dependencies were found. `HttpModule` is registered with timeout from `client.http.timeout`, but no source code currently calls another service through `HttpService` or axios.

---

## Environment variables

```text
APPLICATION_CONFIG_SERVER  # config-server location used by MicroserviceCore
APPLICATION_ENV            # runtime environment key
PORT                       # HTTP listen port
MONGODB_PROTOCOL           # protocol prepended to decoded Mongo URI
MONGODB_URI                # base64 encoded Mongo host/db URI
MONGODB_USER               # Mongo user
MONGODB_PASS               # Mongo password
```

Config-server keys used by the code:

```text
client.http.timeout  # loaded as HTTPCLIENT_TIMEOUT
utils.languages      # JSON array loaded as LANGUAGES, QA has ["es", "en", "pt"]
client.mongo.uri     # QA source for Mongo destination
```

---

## Main flow

```mermaid
sequenceDiagram
    participant Caller as Caller service or MFE
    participant API as brand-products-ms
    participant Brands as AncillaryMaintainer collection
    participant Products as ProductMaintainer collection

    Caller->>API: POST /v1/products/brand { brandId?, bookingDate?, language? }
    API->>Products: find all products
    API->>Brands: find brands by date range and optional brandId list
    API->>API: For requested language or configured languages, join products by productId + language
    API-->>Caller: { brands: [{ brandId, brandName, products, excludedProducts, validity }] }
```

Deletion flow for product catalog cleanup:

```mermaid
sequenceDiagram
    participant Admin as Admin/API caller
    participant API as brand-products-ms
    participant Mongo as Mongo session
    participant Brands as AncillaryMaintainer
    participant Products as ProductMaintainer

    Admin->>API: DELETE /v1/products?id=<productId>
    API->>Mongo: start transaction
    API->>Brands: $pull productId from brand products[]
    API->>Products: deleteMany({ productId })
    alt no brand patched and no product deleted
        API->>Mongo: abort
        API-->>Admin: 404 product id does not exist
    else product or brand updated
        API->>Mongo: commit
        API-->>Admin: product removed
    end
```

---

## Local setup

```bash
npm install
npm run start:dev
npm test
npm run build
```

Variables come from `.env.local` for local work and `configuration-qa-k8s/brand-products-ms-qa.yml` through config-server in QA.

---

## Special notes

- `v2` endpoints were added on the latest visible commit (`b2b29f3`, 2026-06-05) for EntraID SSO. They mirror v1 behavior but use `Roles(...)` instead of v1 `Scopes(...)`.
- Both `EntraIdGuard` and `AuthCloudGuard` are registered globally as `APP_GUARD`. The effective auth behavior depends on `@skyairline/lib-auth` guard handling when one controller uses roles and the other uses scopes.
- The source has `AncillariesMaintainerGateway` and `BrandsMaintainerGateway` with overlapping `findAncillaryByData()` behavior; the interactor uses `BrandsMaintainerGateway`.

---

## Detected problems

| Priority | Problem | Location | Suggestion |
|----------|---------|----------|------------|
| Alta | `ProductMaintainer` is registered twice in `MongooseModule.forFeature`. | `src/microservice/infraestructure/persistence/persistence.module.ts:15` and `:19` | Remove the duplicated registration to avoid confusing module metadata and tests. |
| Media | Product id generation is random and only de-duplicates by `code` within the current request, not against existing persisted products. Duplicate `productId` collision is unlikely but not impossible, and duplicate product definitions by code/language are not prevented here. | `src/microservice/application-core/products-maintainer/uses-cases/create-products.interactor.ts:24` and `:36` | Add uniqueness constraints or lookup/upsert behavior for product identity. |
| Media | `LANGUAGES` is parsed with `JSON.parse()` during interactor construction; malformed config prevents startup/use of this provider. | `src/microservice/application-core/ancillaries-maintainer/uses-cases/ancillaries-maintainer.interactor.ts:18` | Validate config at bootstrap and fail with a clear message or fallback. |
| Media | Mongo URI handling expects `MONGODB_URI` to be base64 and builds credentials separately, while QA YAML exposes a full Mongo URI through config-server. | `src/microservice/infraestructure/configuration/persistence.configuration.ts:8` | Confirm config-server transforms `client.mongo.uri` into these env vars; otherwise local/QA config shapes can drift. |
| Baja | README remains the NestJS scaffold and does not describe the brand-products contract, v1/v2 auth split, Mongo collections, or admin endpoints. | `README.md` | Replace scaffold with service-specific setup and API notes. |

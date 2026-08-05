# app-external-wallets-ms
> Versión: 1.2.0 (NestJS 10, Node 22) | Última actualización: 14-07-2026

Microservicio que genera **tarjetas de embarque (boarding pass) para las billeteras externas del teléfono** (Apple Wallet / Google Wallet). Recibe los datos del vuelo/pasajero y produce el archivo firmado **`.pkpass`** (Apple Wallet) listo para agregar al teléfono. Es la pieza que permite al pasajero llevar su boarding pass en Apple Wallet.

> ⚠️ Corrige el doc previo: **no** es "Apple Pay para pagos". Es **Apple Wallet (passes/boarding pass)**, no un medio de pago.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Usado por (HTTP)**: app móvil / check-in que ofrece "Agregar a Apple Wallet".
- **Yo llamo (HTTP)**: `timeZone.client` (zona horaria del vuelo), `jsonplaceholder.client` (placeholder/base plantilla).
- **Firma**: genera y firma el `.pkpass` con **passkit-generator** + **node-forge** (certificados Apple).
- **Base de datos**: MongoDB (Mongoose 8).

---

---

## Stack

- Runtime: **Node.js 22 + NestJS 10** (Clean Architecture)
- Passes: **passkit** / **passkit-generator** + **node-forge** (firma de `.pkpass`)
- Base de datos: **MongoDB** (Mongoose 8)
- Docs: Swagger (`@ApiTags('BoardingPass')`)

---

## HTTP API

**Base**: `v1/boarding-pass`

| Método | Endpoint | Content-Type | Descripción |
|--------|----------|--------------|-------------|
| `POST` | `v1/boarding-pass/apple` | `application/vnd.apple.pkpass` | Genera y devuelve el `.pkpass` de Apple Wallet (attachment `boarding-pass.pkpass`) |

> El interactor `GenerateBoardingPassInteractor` expone `.forApple(...)` (y está preparado para variantes por proveedor de wallet).

---

## Casos de uso (interactors)

| Interactor | Descripción |
|-----------|-------------|
| `generate-boarding-pass` (`forApple`) | Arma el pass, lo firma con los certificados Apple y devuelve el buffer `.pkpass` |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant APP as App / Check-in
    participant MS as app-external-wallets-ms
    participant TZ as timeZone service

    APP->>MS: POST v1/boarding-pass/apple (datos del vuelo/pax)
    MS->>TZ: Resuelve zona horaria del vuelo
    MS->>MS: Arma + firma .pkpass (passkit-generator + node-forge)
    MS-->>APP: application/vnd.apple.pkpass (descarga)
```

---

## Notas especiales

- **Wallet ≠ Pay**: genera **passes** (boarding pass), no procesa pagos. Recategorizar mentalmente fuera de "medios de pago".
- **Certificados Apple**: requiere certificados/keys de Apple Wallet como secretos; la firma es la parte crítica.
- **Stack moderno** (Node 22 / NestJS 10). `jsonplaceholder.client` parece placeholder de scaffolding — revisar si sigue en uso.

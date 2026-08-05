# wallet-mercadopublico-ms
> Versión: 1.0.0 | Última actualización: 07-07-2026

Microservicio de **integración de pago con Mercado Público** (plataforma de compras
estatales de Chile, ChileCompra). Crea la orden de pago del canal de licitaciones
públicas contra el proveedor correspondiente. Aísla al wallet del medio de pago
del mercado público.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: checkout del mercado público (`app-public-market-checkout`), wallet (HTTP `mercadopublico/create/order`)
- **Llamo a**: proveedor de pago Mercado Público (`mercadopublico.client`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Auth: `@skyairline/lib-auth`, `@nestjs/jwt`
- Puerto contenedor: 3000

> El `package.json` conserva el nombre de plantilla `ms-arquitecturabase-nestjs`.

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `create-order-mercadopublico` | `POST mercadopublico/create/order` | Crea la orden de pago del canal Mercado Público |

---

## HTTP API

**Base path**: `/mercadopublico`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/mercadopublico/create/order` | Crear orden de pago |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| Mercado Público (ChileCompra) | `mercadopublico.client` | Orden de pago del canal estatal |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CO as app-public-market-checkout / wallet
    participant MP as wallet-mercadopublico-ms
    participant M as Mercado Público

    CO->>MP: POST /mercadopublico/create/order
    MP->>M: crea orden de pago estatal
    M-->>CO: resultado
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-mercadopublico-ms.yml`

---

## Notas especiales

- Medio de pago específico del **canal de compras estatales** (Chile). Cierra el ciclo de pago del dominio mercado público (`public-market-*`, `app-public-market-checkout`).
- **No confundir** con `wallet-mercadopago-ms` (MercadoPago, pasarela comercial).

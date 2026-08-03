# wallet-exchange-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **tipo de cambio (currency exchange)** del wallet. Dada una
moneda, devuelve la tasa de cambio vigente, consultándola en el CRUD del wallet. Es
la fuente de conversión de moneda que usan los flujos de pago/devolución para
convertir montos entre divisas.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: flujos de pago/devolución que necesitan convertir moneda (HTTP `POST /v1/exchange`)
- **Llamo a**: `wallet-crud-api` (`wallet-crud-api.client`) — donde viven las tasas (`rate`/`exchange`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Auth: `@skyairline/lib-auth`
- HTTP client: axios
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `get-exchange-by-currency` | `POST /v1/exchange` | Devuelve la tasa de cambio para la moneda solicitada |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/exchange` | Obtener tipo de cambio por moneda |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| `wallet-crud-api` (sky-ms-crud-wallet) | `wallet-crud-api.client` | Consulta de tasas (`rate`/`exchange`) |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant FL as Pago / devolución
    participant EX as wallet-exchange-ms
    participant CW as wallet-crud-api

    FL->>EX: POST /v1/exchange (moneda)
    EX->>CW: consulta la tasa vigente
    CW-->>EX: rate
    EX-->>FL: tipo de cambio
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-exchange-ms.yml`

---

## Notas especiales

- Servicio pequeño y muy consumido: la conversión de moneda es transversal a pagos multi-país. La fuente de las tasas es `sky-ms-crud-wallet` (`rate`).
- `wallet-refund-bl` tiene su propio `convert-currency-amount`; este MS centraliza la lectura de la tasa.

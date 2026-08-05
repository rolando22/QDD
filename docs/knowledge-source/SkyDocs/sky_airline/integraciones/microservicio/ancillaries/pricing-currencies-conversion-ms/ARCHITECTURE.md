# pricing-currencies-conversion-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **conversión de moneda para pricing**. Convierte precios entre divisas
usando las tasas de cambio (fuente OANDA), y guarda las tasas que recibe por evento
(`exchange-ratesCaptured`). Es la pieza de conversión de moneda del pricing de venta.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: pricing/venta (HTTP `v1/currencies/conversion/oanda`)
- **Upstream mío** (RabbitMQ): `exchange-ratesCaptured` / `sales` (guarda tasas)

---

## Stack

- Runtime: Node.js + NestJS · MongoDB (Mongoose) · Mensajería `@golevelup/nestjs-rabbitmq` (consumer) · Puerto 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `currencies-conversion` | Convierte precios entre monedas (OANDA) |
| `save-exchange-rate` | Guarda las tasas recibidas por evento |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/v1/currencies/conversion/oanda` | Conversión de moneda (OANDA) |

---

## RabbitMQ (Consume)

| Exchange | Routing Key | Handler |
|----------|-------------|---------|
| `exchange-ratesCaptured` | `sales` | `exchange-rate.message` → `save-exchange-rate` |

---

## Flujo principal

```
1. refinitiv/otro extractor publica exchange-ratesCaptured → save-exchange-rate
2. Pricing → GET /v1/currencies/conversion/oanda → convierte precios
```

---

## Setup local

```bash
npm install && npm run start:dev
```

---

## Notas especiales

- Conversión de moneda del **pricing de venta** (fuente OANDA); consume las tasas capturadas (relacionado con `refinitiv-rate-extractor-job`).

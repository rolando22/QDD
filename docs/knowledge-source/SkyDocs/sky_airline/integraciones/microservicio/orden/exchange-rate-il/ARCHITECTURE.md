# exchange-rate-il
> Versión: (il) | Última actualización: 07-07-2026

Capa de integración de **tipo de cambio** (dominio orden). Provee la conversión de moneda
para las órdenes y guarda las tasas capturadas por evento. Es la fuente de tipo de cambio
del dominio orden (equivalente a `wallet-exchange-ms`/`pricing-currencies-conversion-ms` en
sus dominios).

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: flujos de orden (HTTP `v1/currencies/conversion`)
- **Upstream mío** (RabbitMQ): `exchange-ratesCaptured` / `sales`

---

## Stack
- Node.js + NestJS · MongoDB (Mongoose) · RabbitMQ (consumer) · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `get-exchange-rate` | Conversión de moneda |
| `create-exchange-rate` | Guarda la tasa capturada |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/v1/currencies/conversion` | Conversión de moneda |

---

## RabbitMQ (Consume)
| Exchange | Routing Key |
|----------|-------------|
| `exchange-ratesCaptured` | `sales` |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Tipo de cambio del dominio **orden**; consume `exchange-ratesCaptured` (como `pricing-currencies-conversion-ms`). Fuente: `refinitiv-rate-extractor-job`.

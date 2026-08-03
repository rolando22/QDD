# incentive-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **incentivos** (descuentos/beneficios de compra). Resuelve los
incentivos aplicables a un negocio/compra (uniones/sindicatos, descuento corporativo,
vouchers), consulta la compra por PNR y emite vouchers de incentivo. Complementa a
`incentives-engine` con la lógica de aplicación en la compra.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: flujos de venta (HTTP `v1/incentives`, `v1/business/:id/incentives`)
- **Llamo a**: `union`, `corporate-discount`, `wallet-giftcard`, `booking`

---

## Stack
- Node.js + NestJS · RabbitMQ · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `get-business-incentives` | Incentivos de una empresa |
| `get-api-union` | Beneficio de unión/sindicato |
| `create-api-voucher` | Emite voucher de incentivo |
| `get-purchase-by-pnr` / `create-purchase` | Compra por PNR |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/v1/incentives` | Incentivos aplicables |
| `GET`  | `/v1/business/:id/incentives` | Incentivos por empresa |

---

## Flujo principal
```
1. Venta → GET /v1/incentives (contexto de compra)
2. union / corporate-discount → beneficios
3. create-api-voucher → emite voucher (wallet-giftcard)
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Aplica **incentivos/descuentos** en la compra (uniones, corporativo, vouchers). Complementa a `incentives-engine` (catálogo/reglas) y `pricingfares-bl`.

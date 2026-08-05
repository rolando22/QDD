# payment-management-subscriber-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio **suscriptor de gestión de pagos**. Consume el evento de compra aprobada y
gestiona sus consecuencias: actualiza el CRUD del wallet y el Travel Bank. Es el consumer
que propaga el resultado del pago dentro del wallet.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Upstream mío** (RabbitMQ): compra aprobada (config-driven)
- **Llamo a**: `wallet-crud`, `travel-bank`

---

## Stack
- Node.js + NestJS · RabbitMQ (consumer) · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `purchase-approved` | Procesa la compra aprobada |
| `travel-bank-update` | Actualiza el Travel Bank |
| `payment-management` | Gestión del pago |

---

## Flujo principal
```
1. Compra aprobada (RabbitMQ) → purchase-approved
2. actualiza wallet-crud + travel-bank
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Consumer de **pago aprobado** que propaga al wallet/Travel Bank. Ver [flujo-pago-wallet.md](../../../../flujos/flujo-pago-wallet.md).

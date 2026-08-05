# checkout-service
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio de **checkout** — orquesta el proceso de pago con DEUNA vía webhook. Crea la orden de checkout, consume el webhook de DEUNA (`deuna/webhook`), procesa el resultado y actualiza el estado del pago/orden. Es el servicio de checkout que integra la pasarela DEUNA end-to-end.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: DEUNA (webhook `deuna/webhook`), checkout
- **Relacionado**: `wallet-deuna-il` (integración DEUNA)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `create-order` / `update-order` | Orden de checkout |
| `process-webhook` / `consume-webhook` | Webhook DEUNA |
| `update-payment-status` | Estado del pago |

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/deuna/webhook` | Webhook de DEUNA |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Checkout con **DEUNA** (webhook-driven); complementa a `wallet-deuna-il`. DB `checkout_service_qa_db` (compartida). Ver [flujo-pago-wallet.md](../../../../flujos/flujo-pago-wallet.md).

# management-credit-line-subscriber-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio **suscriptor de gestión de línea de crédito**. Consume eventos de creación/
actualización de línea de crédito y los aplica (crea, actualiza, reconcilia) en el wallet.
Es el consumer que mantiene sincronizada la línea de crédito corporativa.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Upstream mío** (RabbitMQ): `update-credit-line`, `new-credit-line`
- **Llamo a**: `wallet-credit-line-bl`

---

## Stack
- Node.js + NestJS · RabbitMQ (consumer) · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `create-credit-line` / `update-credit-line` | Crea/actualiza la línea de crédito |
| `reconciliation-credit-line` | Reconcilia la línea de crédito |

---

## RabbitMQ (Consume)
| Routing Keys | Handler |
|--------------|---------|
| `update-credit-line`, `new-credit-line` | `rabbit-mq.subscriber` |

---

## Flujo principal
```
1. Evento new/update-credit-line (RabbitMQ)
2. crea/actualiza/reconcilia en wallet-credit-line-bl
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Consumer de sincronización de **línea de crédito** (corporativa). Ver `wallet-credit-line-ms`/`-bff` y `business-credit-line`.

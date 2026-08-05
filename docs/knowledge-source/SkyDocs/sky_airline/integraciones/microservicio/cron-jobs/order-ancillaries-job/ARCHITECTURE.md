# order-ancillaries-job
> Versión: (job) | Última actualización: 07-07-2026

**Job de expiración de órdenes de ancillaries.** Cron que dispara la expiración de las
órdenes de servicios adicionales vencidas (no pagadas a tiempo) llamando a
`order-ancillaries-bl`. Libera el inventario reservado por órdenes que no se concretaron.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Corre como job** (cron) · **Llamo a**: `order-ancillaries-bl`

---

## Stack
- Node.js + NestJS + `@nestjs/schedule` · Puerto 3000

---

## Cron Jobs
| Interactor | Descripción |
|-----------|-------------|
| `expire-orders` | Expira órdenes de ancillaries vencidas |

---

## Flujo principal
```
1. Scheduler → expire-orders
2. order-ancillaries-bl → expira las órdenes vencidas
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Dispara la expiración de `order-ancillaries-bl` desde afuera (cron). Par job/BL.

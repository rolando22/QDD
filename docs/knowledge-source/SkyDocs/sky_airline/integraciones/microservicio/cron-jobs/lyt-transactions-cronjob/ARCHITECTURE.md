# lyt-transactions-cronjob
> Versión: (job) | Última actualización: 07-07-2026

**Job de transacciones de loyalty.** Cron que procesa/sincroniza periódicamente las
transacciones de puntos (loyalty) — por ejemplo, acreditaciones/movimientos pendientes —
consultando el servicio de transacciones de loyalty. Mantiene al día el ledger de puntos.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Corre como job** (cron) · **Llamo a**: `loyalty-transactions` (`loyalty-transactions.client`)

---

## Stack
- Node.js + NestJS + cron · Puerto 3000

---

## Cron Jobs
| Job | Descripción |
|-----|-------------|
| (loyalty transactions) | Procesa/sincroniza las transacciones de puntos |

---

## Flujo principal
```
1. Scheduler → procesa transacciones de loyalty
2. loyalty-transactions.client → sincroniza el ledger
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Mantenimiento programado del **ledger de puntos** (loyalty). Relacionado con `sky-loyalty-ms`.

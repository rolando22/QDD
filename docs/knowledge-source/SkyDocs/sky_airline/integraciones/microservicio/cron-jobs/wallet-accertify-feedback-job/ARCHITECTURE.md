# wallet-accertify-feedback-job
> Versión: 1.0.0 | Última actualización: 07-07-2026

**Job de feedback a Accertify.** Cron que dispara periódicamente el envío masivo de
feedback de transacciones a Accertify (plataforma antifraude): toma los pagos con
su resultado real desde el CRUD del wallet y los reporta a Accertify para alimentar
su modelo de riesgo. Cierra el ciclo de aprendizaje del antifraude.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Corre como job** (cron)
- **Llamo a**: `wallet-accertify-api` (`wallet-accertify-api.client` → `wallet-accertify-ms`), `wallet-crud-api` (pagos)

---

## Stack

- Runtime: Node.js + NestJS + `@nestjs/schedule` (cron)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Cron Jobs

| Interactor | Schedule | Descripción |
|-----------|----------|-------------|
| `trigger-bulk-creation` | `CronExpression.EVERY_*` | Envía en lote el feedback de transacciones a Accertify |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| `wallet-accertify-ms` | `wallet-accertify-api.client` | Envío de feedback antifraude |
| `sky-ms-crud-wallet` | `wallet-crud-api.client` | Pagos con su resultado real |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CRON as Scheduler
    participant FJ as wallet-accertify-feedback-job
    participant CW as wallet-crud-api
    participant AC as wallet-accertify-ms → Accertify

    CRON->>FJ: EVERY_* → trigger-bulk-creation
    FJ->>CW: pagos con resultado real
    FJ->>AC: envía feedback en lote
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

---

## Notas especiales

- Cierra el bucle antifraude: `wallet-accertify-ms` evalúa el riesgo en el pago; este job le devuelve el **resultado real** para reentrenar el modelo. Ver [flujo-pago-wallet.md](../../../../flujos/flujo-pago-wallet.md).

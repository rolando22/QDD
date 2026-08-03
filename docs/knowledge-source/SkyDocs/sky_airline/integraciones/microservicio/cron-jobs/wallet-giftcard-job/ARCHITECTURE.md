# wallet-giftcard-job
> Versión: 1.0.0 | Última actualización: 07-07-2026

**Job diario de gift cards.** Cron que dispara la revisión/actualización del estado
de las gift cards (por ejemplo, marcar como expiradas las vencidas) llamando a
`wallet-giftcard-ms`. Es el disparador temporal del ciclo de vida de las gift cards.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Corre como job** (cron diario): sin HTTP de negocio
- **Llamo a**: `wallet-giftcard-ms` (`giftcard-ms.client`)

---

## Stack

- Runtime: Node.js + NestJS + `@nestjs/schedule` (cron)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Cron Jobs

| Interactor | Schedule | Descripción |
|-----------|----------|-------------|
| `trigger-giftcard-status` | `EVERY_DAY_AT_*` | Dispara la actualización de estado de gift cards (expiración/estado) en `wallet-giftcard-ms` |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| `wallet-giftcard-ms` | `giftcard-ms.client` | Actualiza estado / expira gift cards |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CRON as Scheduler
    participant GJ as wallet-giftcard-job
    participant GC as wallet-giftcard-ms

    CRON->>GJ: EVERY_DAY_AT_* → trigger-giftcard-status
    GJ->>GC: dispara actualización de estado (expira vencidas)
    GC-->>GJ: resultado
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-giftcard-job.yml`

---

## Notas especiales

- Complementa la lógica de `wallet-giftcard-ms` (`expire-giftcards-job` interno) disparándola desde afuera de forma programada.
- Job pequeño de un solo propósito.

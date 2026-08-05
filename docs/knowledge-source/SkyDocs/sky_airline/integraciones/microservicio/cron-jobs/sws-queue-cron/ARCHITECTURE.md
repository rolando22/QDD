# sws-queue-cron
> Versión: 1.0.0 | Última actualización: 07-07-2026

Job programado (cron) que **procesa las colas de Sabre (SWS queues)**. Gestiona la
configuración dinámica de los crons y drena/procesa las colas de PNR de Sabre
(revisiones, afectaciones), publicando a RabbitMQ los movimientos para que los
consumidores (ej: `register-affectation-bl`) reaccionen. Registra estadísticas de
ejecución.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Corre como job** (cron): drena las colas de Sabre y publica los resultados
- **Publico** (RabbitMQ): movimientos/afectaciones de PNR consumidos por `register-affectation-bl` (`sws-queue-core`) y otros
- **Config dinámica**: guarda/actualiza los crons en Mongo (colección `services`)

---

## Stack

- Runtime: Node.js + NestJS + `@nestjs/schedule` (cron)
- Base de datos: MongoDB (Mongoose) — colecciones `services` (config de crons), `stats`
- Mensajería: `@golevelup/nestjs-rabbitmq`
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

> El `package.json` conserva el nombre de plantilla `ms-arquitecturabase-nestjs`.

---

## Use Cases / Jobs

| Job / Interactor | Descripción |
|------------------|-------------|
| `update-crons-config.job` | Cron que aplica la configuración dinámica de los jobs |
| `update-crons-config` | Actualiza la configuración de crons en `services` |

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `services` | Configuración de los crons/servicios (schedules dinámicos) |
| `stats` | Estadísticas de ejecución de las colas |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CRON as Scheduler
    participant Q as sws-queue-cron
    participant SAB as Sabre (SWS queues)
    participant BUS as RabbitMQ (sws-queue-core)
    participant AFF as register-affectation-bl

    CRON->>Q: dispara job (según services)
    Q->>SAB: drena la cola de PNR
    Q->>BUS: publica movimientos/afectaciones
    BUS->>AFF: consume (pnr_queue_rev_*)
    Q->>Q: registra stats
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/sws-queue-cron.yml`

---

## Notas especiales

- **Config de crons en DB**: los schedules se administran en la colección `services` (dinámico, sin redeploy).
- Alimenta la cadena de afectaciones: `sws-queue-cron` → RabbitMQ → `register-affectation-bl`.

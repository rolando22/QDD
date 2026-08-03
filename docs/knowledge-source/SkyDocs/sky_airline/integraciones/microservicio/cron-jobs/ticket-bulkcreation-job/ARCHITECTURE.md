# ticket-bulkcreation-job
> Versión: 1.0.0 | Última actualización: 07-07-2026

**Job de creación masiva de tickets/casos.** Cron que dispara periódicamente la
generación en lote de tickets (casos de atención/Salesforce) llamando al API de
tickets. Automatiza la creación de tickets que de otro modo serían manuales.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Corre como job** (cron)
- **Llamo a**: API de tickets (`ticket-api.client` → `servicios-ticket-management-ms`/`-bl`)

---

## Stack

- Runtime: Node.js + NestJS + `@nestjs/schedule` (cron)
- Base de datos: MongoDB (Mongoose)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Cron Jobs

| Interactor | Schedule | Descripción |
|-----------|----------|-------------|
| `trigger-bulk-creation` | `CronExpression.EVERY_*` | Crea tickets en lote vía el API de tickets |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| `servicios-ticket-management-ms` / `-bl` | `ticket-api.client` | Creación de tickets/casos |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CRON as Scheduler
    participant TJ as ticket-bulkcreation-job
    participant TK as ticket-api (servicios-ticket-management)

    CRON->>TJ: EVERY_* → trigger-bulk-creation
    TJ->>TK: crea tickets en lote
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

- Existe un duplicado `ticket-bulkcreation-jobDep` (sufijo `Dep` = deprecado) — este es el vigente.
- Relacionado con `servicios-ticket-management-ms` (integración Salesforce).

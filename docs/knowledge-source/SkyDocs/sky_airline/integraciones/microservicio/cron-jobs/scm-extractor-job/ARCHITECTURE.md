# scm-extractor-job
> Versión: 1.0.0 | Última actualización: 07-07-2026

**Job extractor de correos (SCM).** Revisa periódicamente una casilla de correo de
Microsoft (vía Microsoft Graph) para extraer los emails relevantes (típicamente
confirmaciones/mensajes recibidos por BCC), los procesa y los marca como leídos.
Registra qué correos ya leyó para no reprocesarlos. Es el ingreso automatizado de
información desde el buzón hacia el ecosistema.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Corre como job** (cron): revisa el inbox y publica/procesa
- **Llamo a**: Microsoft Graph (`graph-microsoft.client`) — lectura de correos
- **Mensajería**: `scm-extractor-exch` (`start-check-inbox`, mark-emails-as-read)

---

## Stack

- Runtime: Node.js + NestJS + cron (`@nestjs/schedule`)
- Base de datos: MongoDB (Mongoose) — colección `scmBccReads`
- Mensajería: `@golevelup/nestjs-rabbitmq`
- Integración: Microsoft Graph API
- Auth: `@skyairline/lib-auth`
- Server QA: `https://scm-extractor-job-qa.skyairline.com/v1`

---

## Use Cases / Jobs

| Interactor | Descripción |
|-----------|-------------|
| `check-inbox` | Revisa el buzón (Microsoft Graph) y extrae correos nuevos |
| `mark-emails-as-read` | Marca como leídos los correos procesados |

---

## RabbitMQ

| Rol | Exchange | Routing Key | Queue |
|-----|----------|-------------|-------|
| Consume | `scm-extractor-exch` | `start-check-inbox` | `check-inbox` — dispara la revisión |
| (mark) | `scm-extractor-exch` | (mark-emails-as-read) | marca leídos |

Cron: `check-inbox.job` corre con `CronExpression.EVERY_*` (revisión periódica).

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `scmBccReads` | Registro de correos ya leídos/procesados (evita reprocesar) |

---

## Dependencias externas

| Servicio | Cliente | Uso |
|----------|---------|-----|
| Microsoft Graph | `graph-microsoft.client` | Leer y marcar correos del buzón |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CRON as Scheduler
    participant SCM as scm-extractor-job
    participant MG as Microsoft Graph (buzón)
    participant DB as MongoDB (scmBccReads)

    CRON->>SCM: EVERY_* → check-inbox
    SCM->>MG: lee correos nuevos (no en scmBccReads)
    SCM->>SCM: procesa el contenido
    SCM->>MG: mark-emails-as-read
    SCM->>DB: registra en scmBccReads
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/scm-extractor-job.yml`

---

## Notas especiales

- **SCM = extractor de correos**: automatiza el ingreso de información desde un buzón Microsoft (BCC) al ecosistema.
- Idempotente: usa `scmBccReads` para no reprocesar correos ya vistos.

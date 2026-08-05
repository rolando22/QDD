# scm-register-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **registro de campañas SCM** (email marketing / tracking).
Registra las campañas y sus lecturas: procesa los pixels de apertura (tracking open),
los correos decodificados por BCC y las lecturas, para medir la efectividad de las
campañas de email. Es la contraparte de `scm-extractor-job` en el pipeline SCM.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: el pixel de tracking de los emails (HTTP `tracking/v1/open`)
- **Upstream mío** (RabbitMQ): `scm-register-exch` (`scm-pixel-read`, `scm-bcc-decoded`)
- **Relacionado**: `scm-extractor-job` (extrae los correos del buzón)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colecciones `scmRegisterMail`, `scmCampaign`
- Mensajería: `@golevelup/nestjs-rabbitmq` (consumers)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `tracking-open` | `GET tracking/v1/open` | Registra la apertura del email (pixel) |
| `upsert-campaign` | RabbitMQ | Registra/actualiza la campaña |
| `upsert-register` | RabbitMQ | Registra la lectura del correo |
| `publish-mail-extraction` | interno | Dispara la extracción del correo |

---

## HTTP API

**Base path**: `/tracking`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/tracking/v1/open` | Pixel de apertura de email |

---

## RabbitMQ (Consume)

| Exchange | Routing Keys | Handler |
|----------|--------------|---------|
| `scm-register-exch` | `scm-pixel-read`, `scm-bcc-decoded` | `campaign.subscriber` / `pixel-read.subscriber` |

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `scmCampaign` | Campañas de email |
| `scmRegisterMail` | Registro de correos/lecturas |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant EM as Email (pixel)
    participant SCM as scm-register-bl
    participant EXT as scm-extractor-job
    participant DB as MongoDB (scmCampaign)

    EM->>SCM: GET /tracking/v1/open (apertura)
    EXT->>SCM: scm-pixel-read / scm-bcc-decoded (RabbitMQ)
    SCM->>DB: upsert campaña + registro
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

- Parte del pipeline **SCM (email marketing)**: `scm-extractor-job` lee el buzón → publica a `scm-register-exch` → este BL registra campañas/lecturas (open tracking).

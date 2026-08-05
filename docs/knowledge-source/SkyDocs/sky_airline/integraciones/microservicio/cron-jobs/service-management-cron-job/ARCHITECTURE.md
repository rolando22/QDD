# service-management-cron-job
> Versión: 1.6.0 (NestJS, Node 18) | Última actualización: 14-07-2026

Job programado que **sincroniza los tickets de atención con Salesforce** (Service Management). Cada minuto toma los tickets **pendientes** de envío y los crea/actualiza en Salesforce, y reprocesa los tickets **fallidos** (reintentos). Emite notificaciones del resultado. Es el motor de integración asíncrona entre el dominio de servicios de Sky y el CRM Salesforce.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Disparado por**: **cron interno** `@Cron(EVERY_MINUTE)` — jobs `pending-tickets` y `failed-tickets`.
- **Yo llamo (HTTP)**:
  - `salesforce` (`salesforce.client`) — crear/actualizar el caso en el CRM.
  - `notification-ms` (`notification-ms.client`) — notificar resultado.
- **Base de datos**: MongoDB — colecciones `ticket`, `ticket-v2`, `typology`.
- **Relacionado con**: `ms-service-management` / `servicemanagement-ms` (produce los tickets que este job despacha).

---

---

## Stack

- Runtime: **Node.js 18 + NestJS 9** (Clean Architecture, `src/microservice/{application-core, infraestructure, user-interface}`)
- Scheduler: `@nestjs/schedule`
- Base de datos: **MongoDB** (Mongoose 8)
- Integraciones: Salesforce (HTTP), notification-ms

---

## Cron Jobs

| Job | Schedule | Interactor | Descripción |
|-----|----------|-----------|-------------|
| `pending-tickets.job` | `EVERY_MINUTE` | `process-pending-tickets` / `job-pending-tickets` (v1 y v2) | Envía tickets pendientes a Salesforce |
| `failed-tickets.job` | `EVERY_MINUTE` | `process-failed-tickets` (v1 y v2) | Reintenta tickets que fallaron |

> Coexisten flujos **v1 y v2** (migración de esquema `ticket` → `ticket-v2`).

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `ticket` / `ticket-v2` | Tickets de atención a sincronizar (v1 legacy / v2 nuevo) |
| `typology` | Tipologías/categorías de ticket |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| Salesforce | `salesforce.client` | Crear/actualizar el caso en el CRM |
| `notification-ms` | `notification-ms.client` | Notificar el resultado del envío |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CR as Cron (cada minuto)
    participant JOB as service-management-cron-job
    participant DB as MongoDB
    participant SF as Salesforce
    participant NT as notification-ms

    CR->>JOB: pending-tickets / failed-tickets
    JOB->>DB: Lee tickets pendientes/fallidos
    JOB->>SF: Crea/actualiza caso (CRM)
    alt éxito
        JOB->>DB: Marca enviado
        JOB->>NT: Notifica
    else falla
        JOB->>DB: Marca failed (reintento próximo minuto)
    end
```

---

## Notas especiales

- **Alta frecuencia**: dos crons cada minuto (pending + failed) → despacho casi en tiempo real hacia Salesforce con reintentos.
- **v1/v2 conviven**: hay interactores y schemas duplicados (`*-v2`) por una migración en curso; verificar cuál está activo por config.
- Par de `ms-service-management` (productor de tickets).

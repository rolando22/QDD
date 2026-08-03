# operations-cron-job
> Versión: 1.2.0 (NestJS, "ops-extractor-job") | Última actualización: 14-07-2026

Hub de **jobs programados de integración operacional** de Sky. Concentra varios extractores/notificadores hacia sistemas de operaciones de vuelo y despacho: briefings de vuelo (**FliteBrief**), datos de tripulación **APIS**, mensajería y datos de navegación **Jeppesen** (Messenger + SkyWise), **manifiestos de embarque** (boarding manifests/legs), reenvío de manifiestos **ADP/LAP**, y sincronización con **INK**, **Motion** y timeline. Cada integración corre en su propio cron dentro del mismo microservicio.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Disparado por**: múltiples `@Cron` internos (5 min a 6 h según la integración).
- **Yo llamo (HTTP)** — clientes en `infraestructure/microservice-clients/http/`:
  - `fliteBrief`, `apis-crew-extractor`, `jeppesen-messenger`, `jeppesen-skywise`, `boarding-flight-manifests`, `boarding-fligth-legs`, `lap-notifier`, `ink-extractor`, `motion`, `timeline`.
- **Mensajería**: `@golevelup/nestjs-rabbitmq` (publica/consume según integración).
- **Base de datos**: MongoDB (Mongoose 5).

---

---

## Stack

- Runtime: **Node.js + NestJS 7** (Clean Architecture, `src/microservice/...`)
- Scheduler: `@nestjs/schedule` (`@Cron`)
- Mensajería: `@golevelup/nestjs-rabbitmq`
- Base de datos: **MongoDB** (Mongoose 5)
- HTTP: Axios

---

## Cron Jobs

| Controller / Job | Schedule | Integración |
|------------------|----------|-------------|
| `fliteBrief` | `EVERY_5_MINUTES` | Briefings de vuelo (FliteBrief) |
| `apis-crew-extractor` | `EVERY_5_MINUTES` | Datos de tripulación APIS |
| `boarding-flight-legs` | `EVERY_5_MINUTES` | Legs de embarque |
| `jeppesen-messenger` | `0 */15 * * * *` (cada 15 min) | Mensajería Jeppesen |
| `jeppesen-skywise` | `EVERY_30_MINUTES` | Jeppesen SkyWise |
| `boarding-flight-manifests` | `EVERY_30_MINUTES` | Manifiestos de embarque |
| `lap-manifest-resend` | `EVERY_30_MINUTES` | Reenvío de manifiesto LAP |
| `adp-manifest-resend` | `EVERY_6_HOURS` | Reenvío de manifiesto ADP |

---

## Dependencias externas (HTTP)

| Cliente | Sistema / uso |
|---------|---------------|
| `fliteBrief.client` | FliteBrief (briefing de despacho) |
| `apis-crew-extractor.client` | APIS (Advance Passenger Information — crew) |
| `jeppesen-messenger.client` / `jeppesen-skywise.client` | Jeppesen (navegación/mensajería) |
| `boarding-flight-manifests.client` / `boarding-fligth-legs.client` | Manifiestos y legs de embarque |
| `lap-notifier.client` | Notificación LAP |
| `ink-extractor.client` | INK (DCS/reservas) |
| `motion.client` | Motion |
| `timeline.client` | Timeline operacional |

---

## Flujo principal

```
Cada N minutos (según integración):
1. El cron correspondiente se dispara
2. Extrae/consulta datos (INK, APIS, boarding, timeline)
3. Los transforma y los envía al sistema destino (Jeppesen, FliteBrief, manifests ADP/LAP)
4. Persiste estado en Mongo / publica en RabbitMQ si aplica
```

---

## Notas especiales

- **Es un hub, no un solo job**: agrupa ~8-10 integraciones operacionales con schedules distintos. La descripción previa ("tareas operacionales cada 5 min") era incompleta.
- **Nombre del repo vs paquete**: repo `operations-cron-job`, paquete `ops-extractor-job`.
- **NestJS 7** (versión antigua) — candidato a actualización.
- Integraciones con proveedores externos críticos (Jeppesen, FliteBrief, APIS) — cambios aquí impactan despacho de vuelos.

# app-landing-standby-mmb
> Versión: 1.0.x | Última actualización: 14-07-2026

Microfrontend **landing (informativo) del servicio standby dentro de Manage My Booking (MMB)** de Sky. Página presentacional que explica el servicio de lista de espera/standby. No consume backend: es contenido estático montado por el shell como `single-spa` (la gestión real del standby vive en operaciones/`skyfly-cron-job`).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell del sitio MMB (single-spa).
- **HTTP**: ninguno — MFE presentacional (`App.vue`).

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue + TypeScript |
| MFE | **single-spa** (`@skyairline/app-landing-standby-mmb`) |
| Contenido | estático (sin backend) |

---

## Notas especiales

- **Presentacional**: informa sobre standby en MMB; la lógica de la standByList está en `skyfly-cron-job`/operaciones. Familia `app-landing-*`.

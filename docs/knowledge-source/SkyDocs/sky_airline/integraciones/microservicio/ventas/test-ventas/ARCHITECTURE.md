# test-ventas
> Versión: (stub NestJS 10 + Express) | Última actualización: 14-07-2026

Repo **placeholder / smoke-test del dominio ventas**. No tiene lógica de negocio: contiene un microservicio mínimo (un `app.js` Express y un esqueleto NestJS 10 con `ventas.controller`) que sólo expone endpoints de **health/liveness** y un `/api/test`. Sirve como plantilla/verificación de despliegue del dominio ventas o como reserva de nombre; el contenido productivo vive en otros repos/ramas.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Estado**: placeholder/test — sin integraciones reales.
- Expone sólo probes de plataforma.

---

## Stack

- Runtime: **NestJS 10** (`src/microservice`) + un `app.js` **Express** simple
- Deps declaradas: mongoose 8, axios (no usadas para negocio)

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/live` · `/health` · `/` | Probes de liveness/health |
| `GET` | `/api/test` | Endpoint de prueba |
| `GET` | `/live` (ventas.controller, NestJS) | Liveness del esqueleto NestJS |

---

## Notas especiales

- **Sin valor productivo**: es un stub. Útil sólo para validar pipeline/despliegue del dominio ventas.
- Convive dos arranques (Express `app.js` + NestJS `src/microservice`) → probablemente restos de scaffolding. Candidato a limpieza o a convertirse en un MS real.

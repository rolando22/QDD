# corporate-notification-bl
> Versión: (bl/ms) | Última actualización: 07-07-2026

Capa de negocio de **notificaciones corporativas** (in-app/gestión). Crea y elimina notificaciones para los usuarios del portal corporativo (avisos, alertas). Es la gestión de notificaciones del canal B2B.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: portal corporativo (HTTP `v1/notification`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `send-notification` / `remove-notification` | Crea/elimina notificación |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/notification` | Crear notificación |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Notificaciones **in-app** del portal B2B (par con `corporate-notification-hub` = email). Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).

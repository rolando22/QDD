# corp-user-notification-job
> Versión: (bl/ms) | Última actualización: 07-07-2026

**Job de notificación a usuarios corporativos.** Cron que envía notificaciones periódicas a los usuarios del canal B2B (recordatorios, avisos). Automatiza la comunicación programada del canal corporativo.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Corre como job** (cron)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `corp-user-notification` | Notifica a los usuarios corporativos |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Notificación programada a usuarios **B2B**; complementa a `corporate-notification-*`.

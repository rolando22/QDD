# bff-reacomodation
> Versión: (bl/ms) | Última actualización: 07-07-2026

**BFF de reacomodación**. Agrega para el frontend/operaciones la información de reacomodación: vuelos a proteger, rebooking, y envío de mails a los afectados. Es la fachada que consume `skyin-reacomodation-module` y `order-reaccommodation-bl`.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `skyin-reacomodation-module`, reacomodación (HTTP `rebooking`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `get-flights-to-protect` | Vuelos a proteger |
| `send-mail` / `register-send-mail` | Comunicación a afectados |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- BFF de reacomodación; alimenta [flujo-afectaciones.md](../../../../flujos/flujo-afectaciones.md).

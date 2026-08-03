# cancellations-affected-paxs-bl
> Versión: (bl/ms) | Última actualización: 07-07-2026

Capa de negocio de **pasajeros afectados por cancelaciones**. Consolida los pasajeros afectados por cancelaciones de vuelo, identifica los vuelos a proteger y envía las comunicaciones. Alimenta la operación de reacomodación/contingencia.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: operaciones (HTTP `consolidations`)
- **Consume/emite**: eventos de cancelación

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `get-cancellations` / `get-flights-to-protect` | Cancelaciones / vuelos a proteger |
| `send-mail` | Comunicación a afectados |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Consolida **afectados por cancelación**; alimenta [flujo-afectaciones.md](../../../../flujos/flujo-afectaciones.md).

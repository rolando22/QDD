# contactability-bl
> Versión: (bl/ms) | Última actualización: 07-07-2026

Capa de negocio de **contactabilidad** (datos de contacto del cliente) y feature flags de SKY+. Provee el chequeo de feature flags de SKY+ y la información de contactabilidad usada en MMB/atención. Es el backend de `mmb-update-passenger` (contactablity-bl).

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `mmb-update-passenger`, MMB (HTTP `contactability`, `v1/sky-plus-feature-flag/check`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `contactability` | Datos de contactabilidad |
| `sky-plus-feature-flag` | Chequeo de feature flags SKY+ |

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/contactability/v1/sky-plus-feature-flag/check` | Feature flags SKY+ |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Contactabilidad + feature flags SKY+; backend de `mmb-update-passenger` y `mmb-search-booking`. Ver [flujo-mmb.md](../../../../flujos/flujo-mmb.md).

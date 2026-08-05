# business-loyalty-il
> Versión: (bl/ms) | Última actualización: 07-07-2026

Capa de integración de **loyalty para el canal B2B**. Expone el perfil de socio (member) y sus balances/nivel de puntos para el contexto corporativo, integrando con el programa de loyalty. Es el puente loyalty del B2B.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: portal corporativo (HTTP `member/balances`)
- **Llamo a**: loyalty (sky-loyalty-ms)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `find-member` / `find-member-level` / `find-member-balances` | Socio / nivel / balances |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Loyalty del **B2B**; consume `sky-loyalty-ms`. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).

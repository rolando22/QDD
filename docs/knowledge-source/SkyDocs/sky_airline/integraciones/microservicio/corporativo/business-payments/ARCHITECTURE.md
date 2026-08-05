# business-payments
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio de **pagos del canal B2B**. Registra y consulta los pagos de las empresas cliente. Es la capa de pagos del corporativo.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: checkout corporativo (HTTP `payment`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `create-payment` / `get-payment` | Registra/consulta pago |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Pagos del **B2B**. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).

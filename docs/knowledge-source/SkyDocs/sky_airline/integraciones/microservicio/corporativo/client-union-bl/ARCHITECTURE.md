# client-union-bl
> Versión: (bl/ms) | Última actualización: 07-07-2026

Capa de negocio de **uniones/sindicatos y beneficiarios**. Gestiona las uniones (convenios sindicales) y sus beneficiarios, y valida por email si un cliente es beneficiario (para aplicar descuentos de unión). Es la fuente de beneficios de sindicatos que consume `incentives-engine`.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `incentives-engine` (get-flag-beneficiary-by-email), venta (HTTP `v1/beneficiaries`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `create-union` / `create-beneficiary` | Uniones y beneficiarios |
| `get-beneficiary-by-email` | Valida beneficiario por email |

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/beneficiaries` | Crear beneficiario |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Beneficios de **sindicatos/uniones**; consumido por `incentives-engine` (Puerto 4000).

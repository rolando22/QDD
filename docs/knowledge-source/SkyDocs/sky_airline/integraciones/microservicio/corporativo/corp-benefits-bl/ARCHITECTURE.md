# corp-benefits-bl
> Versión: (bl/ms) | Última actualización: 07-07-2026

Capa de negocio de **beneficios corporativos**. Administra los beneficios de las empresas (crear/actualizar/eliminar), sus porcentajes de descuento y la consulta por empresa, publicando los cambios. Es el origen de los beneficios que se replican a `incentives-engine`.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: backoffice corporativo, `skyin-corp-benefits-module` (HTTP `v1/benefits`)
- **Publico**: cambios (replicación a incentives)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `get-benefit-by-business` / `get-percentages` | Consulta |
| `update-benefit` / `delete-benefit` / `publish-event` | Gestión + publicación |

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/v1/benefits` | Beneficios |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Origen de **beneficios corporativos**; se replican vía `corp-benefits-replicate-job`/`incentives-engine-subscriber`. Backend de `skyin-corp-benefits-module`.

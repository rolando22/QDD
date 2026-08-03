# corporate-discount-ms
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio de **descuentos corporativos**. Devuelve los descuentos aplicables a una empresa (por convenio). Es la fuente de descuento B2B que consumen el pricing y `incentive-bl`.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: pricing/venta, `incentive-bl` (HTTP `v1/business/:id/discounts`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `get-business-discount` | Descuentos de la empresa |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/v1/business/:id/discounts` | Descuentos por empresa |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Descuentos por **convenio corporativo**; consumido por el pricing e `incentive-bl`. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).

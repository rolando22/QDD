# external-benefits-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **beneficios externos** (convenios con terceros, ej: Banco de Chile / BCH).
Consulta y aplica beneficios de socios externos a la compra, actualiza su estado al finalizar
el pago y reporta el uso. Es el puente hacia programas de beneficios de partners.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: flujos de venta con convenios (HTTP `v1/consult-bch`, `finish-pay/bch`)
- **Llamo a**: `external-benefits-ms`, `incentive-bl`

---

## Stack
- Node.js + NestJS · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `consult-benefits-bch` | Consulta beneficios (BCH) |
| `update-benefits` | Actualiza estado al pagar |
| `report-benefits` | Reporta el uso |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/consult-bch` | Consultar beneficios |
| `PUT` | `/v1/finish-pay/bch` | Finalizar pago |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Convenios de **beneficios externos** (partners, ej: Banco de Chile). Par con `external-benefits-ms` (integración) e `incentive-bl`.

# refund-myrainfo-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **información de devoluciones MYRA**. Expone reportes y consultas de
las devoluciones ejecutadas vía MYRA (el sistema de nóminas/pagos bancarios), agregando
los datos de payout. Es la vista de reportería de devoluciones del lado MYRA.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: backoffice de devoluciones/finanzas (HTTP `refund-myra/*`)
- **Llamo a**: `payout-refund-ms`

---

## Stack

- Runtime: Node.js + NestJS · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `all-refunds` | `GET refund-myra/all-refunds` | Todas las devoluciones |
| `get-dev-devoluciones` | `GET refund-myra/reports` | Reportes de devoluciones (MYRA) |

---

## HTTP API

**Base path**: `/refund-myra`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/refund-myra/reports` · `/refund-myra/all-refunds` | Reportes/consulta de devoluciones |

---

## Flujo principal

```
1. Backoffice → GET /refund-myra/reports
2. payout-refund-ms → datos de las devoluciones ejecutadas (MYRA)
```

---

## Setup local

```bash
npm install && npm run start:dev
```

---

## Notas especiales

- Reportería de devoluciones del lado **MYRA** (nóminas/pagos). Se relaciona con `wallet-payroll-ms` (integración MYRA) y `payout-refund-ms`. Ver [flujo-devoluciones.md](../../../../flujos/flujo-devoluciones.md).

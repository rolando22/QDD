# corp-payments-conciliations-bl
> Versión: (bl/ms) | Última actualización: 07-07-2026

Capa de negocio de **conciliación de pagos corporativos**. Concilia las facturas/pagos del canal corporativo (crea la conciliación de factura, consulta bancos). Es una pieza de cuadratura financiera del B2B.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: finanzas corporativas (HTTP `invoice`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `create-conciliation-invoice` | Concilia factura |
| `get-banks` | Bancos |

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/invoice` | Conciliar factura |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Conciliación de **pagos/facturas corporativas**; complementa a `corporate-conciliation-bl` y `financial-cron-jobs`.

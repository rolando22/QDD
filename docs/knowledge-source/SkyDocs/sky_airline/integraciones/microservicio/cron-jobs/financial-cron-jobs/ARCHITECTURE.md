# financial-cron-jobs
> Versión: (job) | Última actualización: 07-07-2026

**Jobs financieros programados.** Cron que ejecuta las tareas financieras periódicas:
publicar la facturación de tickets, obtener pagos corporativos, actualizar IATA, emitir
facturas de venta corporativa/retail (RUC Perú), validar tickets Perú y conciliar
facturas/pagos. Es el orquestador de procesos financieros de fondo.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Corre como job** (cron)
- **Llamo a**: Oracle (payment-statements), DTE issuer, notas de crédito, conciliaciones de facturas/pagos

---

## Stack
- Node.js + NestJS + cron · Puerto 3000

---

## Cron Jobs
| Interactor | Descripción |
|-----------|-------------|
| `trigger-publish-ticket-billing` | Publica facturación de tickets |
| `get-payments-corporate` | Pagos corporativos |
| `trigger-update-iata` | Actualiza IATA |
| `trigger-invoice-sale-corporate-retail-ruc-peru` | Facturas de venta (RUC Perú) |
| `trigger-validation-peru-tickets` | Valida tickets Perú |

---

## Dependencias externas
Oracle (`payment-statements-oracle`), `publish-dte-issuer`, `publish-credit-note`, `reconciliations-invoice-payments`.

---

## Flujo principal
```
1. Scheduler → dispara jobs financieros
2. facturación (DTE/IATA) + conciliación + pagos corporativos
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Procesos **financieros/facturación** (DTE, IATA, RUC Perú, conciliación con Oracle). Relacionado con `acepta-integration-ms` (DTE) y `sky-bank-payroll-generation-bl`.

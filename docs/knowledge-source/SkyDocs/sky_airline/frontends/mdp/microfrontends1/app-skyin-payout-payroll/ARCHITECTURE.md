# app-skyin-payout-payroll
> Versión: 1.2.0 | Última actualización: 14-07-2026

Microfrontend del backoffice interno **SkyIn** para la **generación de nóminas bancarias de payout** (reembolsos a clientes). Lista los reembolsos de usuario pendientes de pago, **genera el archivo de nómina bancaria (payroll)** para transferirlos a las cuentas de los clientes, y ejecuta la **conciliación masiva** (bulk conciliation) de los pagos realizados. Es un módulo `single-spa` del dominio de medios de pago (MDP).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell del backoffice **SkyIn** (single-spa).
- **Yo llamo (HTTP)** — vía APIM con subscription keys:
  - `payout-bl` (`VUE_APP_SKY_PAYOUT_BL_URL`) — `GET /user-refund` (reembolsos de usuario a pagar)
  - `bank-payroll-generation-bl` (`VUE_APP_SKY_BANK_PAYROLL_GENERATION_BL_URL`) — `POST /generate` (nómina), `GET` (listar), `POST /bulk-conciliation` (conciliación)
- **Auth**: `VUE_APP_X_API_KEY` + subscription keys por servicio.

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue + TypeScript |
| MFE | **single-spa** (`@skyairline/app-skyin-payout-payroll`) |
| HTTP | Axios (`api/payout.request.ts`, `api/payroll.request.ts`) vía APIM |
| Estado | Vuex modular (`store/modules`, interfaces tipadas) |
| Build | vue-cli-service (`local`/…) |

---

## Endpoints consumidos

| Método | Endpoint | Servicio | Uso |
|--------|----------|----------|-----|
| `GET` | `/user-refund` | payout-bl | Reembolsos de usuario a pagar |
| `POST` | `/generate` | bank-payroll-generation-bl | Genera la nómina bancaria |
| `GET` | `/` | bank-payroll-generation-bl | Lista nóminas generadas |
| `POST` | `/bulk-conciliation` | bank-payroll-generation-bl | Conciliación masiva de pagos |

---

## Estructura principal

```
src/
├── api/
│   ├── payout.request.ts     # GET /user-refund
│   ├── payroll.request.ts    # POST /generate, GET, POST /bulk-conciliation
│   └── interfaces/ICreatePayroll.ts
├── views/payroll/            # pantallas de generación/listado
├── components/payroll/ · components/generals/
└── store/modules/
```

---

## Flujo principal

```
1. Shell SkyIn monta el MFE
2. Lista reembolsos pendientes (GET /user-refund, payout-bl)
3. Genera nómina bancaria con los seleccionados (POST /generate)
4. Tras el pago del banco, concilia (POST /bulk-conciliation)
```

---

## Notas especiales

- **Payout de clientes, no "pago a proveedores/nómina de empleados"**: corrige el doc previo. Es la nómina bancaria para pagar **reembolsos a clientes** (payout).
- **Scope `@skyairline`** aunque es parte de SkyIn (a diferencia de `@skyin/app-skyin-order`).
- Se apoya en `payout-bl` y `bank-payroll-generation-bl`; conecta con el flujo wallet/refund.

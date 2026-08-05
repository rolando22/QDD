# mmb-refund
> Versión: 3.5.0 | Última actualización: 07-07-2026

Microfrontend de **devoluciones** (refund) dentro de *Manage My Booking* (MMB).
Es el asistente self-service con el que el pasajero solicita la devolución de su
compra: elige el tipo/motivo (error de compra, enfermedad/fallecimiento, otros),
ve las condiciones aplicables, revisa el resumen y confirma. Cubre tanto el flujo
automático como el manual, y muestra el resultado.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me monta**: shell/root-config de MMB (single-spa)
- **Llamo a** (vía `services/`): `register-refund-bl`, `refund-rule-bl` (reglas), `pnr-cancel-refund-bl`, `ticket-management-bl`, offload-request
- **Backend principal**: `register-refund-bl` (crea/confirma la orden de devolución)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 3 |
| MFE | single-spa-vue |
| Estado | Pinia |
| UI | ant-design-vue + `vue-tel-input` |
| Ruteo | vue-router |
| i18n | vue-i18n |
| Package name | `@skyairline/mmb-refund` |

---

## Estructura principal

```
src/
├── views/
│   ├── refund-types.vue           # elección de tipo de devolución
│   ├── refund-conditions.vue      # condiciones aplicables
│   ├── refund-buy-mistake-or-others.vue · refund-sickness-or-death.vue  # motivos
│   ├── refund-form.vue            # datos de la solicitud
│   ├── refund-summary.vue · refund-details.vue   # resumen/detalle
│   ├── refund-manual.vue          # flujo manual
│   ├── refund-cancel.vue · successful-refund.vue # cancelación / éxito
├── services/
│   ├── register-refund-bl.js · refund-rule-bl.js
│   ├── pnr-cancel-refund-bl.js · ticket-management-bl.js · offload-request.js · refund.service.js
├── components/ · utils/ · lang/
```

---

## Servicios consumidos

| Servicio | Endpoints | Uso |
|----------|-----------|-----|
| `register-refund-bl` | `/register/v1`, `/v1/confirm`, `/v1/confirm/ticket` | Crear/confirmar la devolución |
| `refund-rule-bl` | (reglas) | Reglas/elegibilidad de devolución |
| `pnr-cancel-refund-bl` | `/v1/pnr/cancel/quote` | Cotización de cancelación del PNR |
| `ticket-management-bl` | `/v1/ticket` | Gestión de tickets |

---

## Flujo principal

```
1. El shell MMB monta el MFE (single-spa)
2. refund-types → el pasajero elige tipo/motivo (error, enfermedad/fallecimiento, otros)
3. refund-rule-bl → condiciones aplicables (refund-conditions)
4. refund-form → datos; pnr-cancel-refund-bl cotiza
5. refund-summary → confirma → register-refund-bl (POST /register/v1 + confirm)
6. successful-refund → resultado
```

---

## Setup local

```bash
npm install
npm run serve
```

---

## Notas especiales

- Frontend directo de `register-refund-bl`; cubre múltiples motivos regulatorios (enfermedad/fallecimiento) con condiciones distintas.

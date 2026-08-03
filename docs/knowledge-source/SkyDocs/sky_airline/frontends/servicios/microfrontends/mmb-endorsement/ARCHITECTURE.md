# mmb-endorsement
> Versión: (mfe) | Última actualización: 07-07-2026

Microfrontend de **endoso (endorsement)** en *Manage My Booking* (MMB). Permite gestionar
el endoso de un ticket —transferir/reasignar el valor de una reserva— con su devolución
asociada y la gestión del ticket. Es una operación específica post-compra.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me monta**: shell `mmb` (single-spa)
- **Llamo a** (vía `services/`): refund.service, ticket-management-bl

---

## Stack
| Componente | Tecnología |
|------------|-----------|
| Framework | Vue · single-spa-vue |
| HTTP | Axios |

---

## Estructura principal
```
src/
├── components/endorsement-form.vue
├── services/refund.service.js · ticket-management-bl.js
```

---

## Flujo principal
```
1. El shell MMB monta el MFE
2. endorsement-form → gestiona el endoso del ticket
3. refund.service + ticket-management-bl → devolución/gestión del ticket
```

---

## Setup local
```bash
npm install && npm run serve
```

---

## Notas especiales
- Operación de **endoso** de ticket en MMB (transferencia de valor); se apoya en el flujo de devoluciones y gestión de tickets. Ver [flujo-mmb.md](../../../../flujos/flujo-mmb.md).

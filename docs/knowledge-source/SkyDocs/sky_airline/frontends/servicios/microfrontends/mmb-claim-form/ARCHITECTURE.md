# mmb-claim-form
> Versión: 0.1.0 | Última actualización: 14-07-2026

Microfrontend del **formulario de reclamos / solicitud de reembolso** dentro de *Manage My Booking* (MMB) de Sky. El pasajero envía un reclamo asociado a su reserva; el MFE crea el **ticket de atención** y dispara la **notificación** correspondiente, apoyándose en las BL de formularios y de tickets. Es la variante "claim/refund" de los formularios MMB (par de `mmb-contact-form`).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell del sitio de servicios/MMB (single-spa).
- **Yo llamo (HTTP)** — vía APIM (`VUE_APP_APIM_URL`, key `VUE_APP_APIM_NCD_KEY`):
  - `form-backoffice-bl` (`services/clients/form-backoffice-bl.js`) — gestión del formulario/reclamo, `POST /v1/notify`
  - `ticket-management-bl` (`services/clients/ticket-management-bl.js`) — `POST /v1/ticket` (crea el caso)
- **Servicios**: `form-claim.service`, `refund.service`.

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue |
| MFE | **single-spa** (`@skyairline/mmb-claim-form`) |
| HTTP | Axios (`services/` + `services/clients/`) vía APIM |
| Build | vue-cli-service (`qa`/…) |

---

## Endpoints consumidos

| Método | Endpoint | Servicio | Uso |
|--------|----------|----------|-----|
| `POST` | `/v1/ticket` | ticket-management-bl | Crear el caso/ticket del reclamo |
| `POST` | `/v1/notify` | form-backoffice-bl | Notificar el reclamo |

---

## Estructura principal

```
src/
├── views/
│   ├── claim-form.vue      # formulario del reclamo
│   └── claim-success.vue   # confirmación
├── services/
│   ├── form-claim.service.js, refund.service.js
│   └── clients/            # form-backoffice-bl, ticket-management-bl
```

---

## Flujo principal

```
1. MFE monta en MMB
2. Pasajero completa el reclamo (claim-form)
3. Se crea el ticket (/v1/ticket, ticket-management-bl) y se notifica (/v1/notify)
4. Muestra confirmación (claim-success)
```

---

## Notas especiales

- **Par de `mmb-contact-form`**: mismo backend de tickets (`ticket-management-bl`) y APIM/NCD key, pero orientado a **reclamos/refund** (agrega `refund.service`).
- Versión temprana (`0.1.0`).

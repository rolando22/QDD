# mmb-contact-form
> Versión: 3.1.1 | Última actualización: 14-07-2026

Microfrontend del **formulario de contacto / apertura de casos** dentro de *Manage My Booking* (MMB) de Sky. Guía al pasajero por un flujo de pasos para registrar un caso de atención (consulta/reclamo) asociado a su reserva: valida el email contra Sabre, clasifica el caso mediante **aeropathways** (árbol de categorías), consulta casos existentes y crea el **ticket** de atención. Es un MFE que se monta en el sitio de servicios/MMB.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell del sitio de servicios/MMB (single-spa).
- **Yo llamo (HTTP)** — vía APIM (`VUE_APP_APIM_URL`, key `VUE_APP_APIM_NCD_KEY`):
  - `aeropath` (`/v1/aeropathways`) — árbol de categorías/enrutamiento del caso (cliente `aeropath-managment`)
  - `validate-email-sabre` (`/v1/email/validate`) — validación de email contra Sabre (cliente `validate-email-sabre-managment`)
  - `get-cases` (`/v1/cases`) — casos existentes del pasajero
  - `ticket-management-bl` (`/v1/ticket`) — creación del ticket de atención
- **Navega a**: CDA (`VUE_APP_CDA_URL`), retail (`VUE_APP_RETAIL_URL`), formulario de refund (`VUE_APP_REFUND_FORM_INIT_URL`).

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue + Composition API (`composables`) |
| MFE | single-spa-vue (`@skyairline/mmb-contact-form`) |
| Estado | store simple (`store/form-data.js`, `store/field-options.js`) |
| HTTP | Axios (`services/` + `services/clients/`) vía APIM |
| Router | vue-router (flujo por pasos, `views/steps`) |
| Build | vue-cli-service (`qa`/`stage`/…) |

---

## Endpoints consumidos

| Método | Endpoint | Servicio | Uso |
|--------|----------|----------|-----|
| `GET` | `/v1/aeropathways` | aeropath | Categorías/enrutamiento del caso |
| `POST` | `/v1/email/validate` | validate-email-sabre | Validar email del pasajero (Sabre) |
| `GET` | `/v1/cases` | get-cases | Casos existentes |
| `POST` | `/v1/ticket` | ticket-management-bl | Crear ticket de atención |

---

## Estructura principal

```
src/
├── views/steps/            # pasos del formulario
├── components/             # case-form, case-info, case-form-result, case-info-result, main-header, drawers
├── services/
│   ├── contact-form.service.js, aeropath.service.js, get-cases.service.js, validate-email-sabre.service.js
│   └── clients/            # aeropath-managment, validate-email-sabre-managment, ticket-management-bl
├── store/                  # form-data, field-options
├── composables/ · utils/ · lang/ · router/
```

---

## Flujo principal (apertura de caso)

```
1. MFE monta en MMB → carga categorías (/v1/aeropathways)
2. Pasajero ingresa email → valida contra Sabre (/v1/email/validate)
3. (opcional) revisa casos previos (/v1/cases)
4. Completa el formulario por pasos → crea ticket (/v1/ticket, ticket-management-bl)
5. Muestra resultado (case-form-result) o deriva a refund/retail/CDA
```

---

## Notas especiales

- **Corrección vs doc previo**: la versión anterior decía que agrupaba "contacto + cambio de vuelo + comprobante"; el código actual (v3.1.1) es un **flujo por pasos de contacto/apertura de caso** con validación Sabre y creación de ticket. No hay `flight-change-form`/`receipt-form` aquí.
- **APIM + NCD key**: todo el consumo pasa por APIM con `VUE_APP_APIM_NCD_KEY`.
- Se apoya en `ticket-management-bl` (mismo backend de tickets que `queue-no-show-cron-job` y `customer_ms`).

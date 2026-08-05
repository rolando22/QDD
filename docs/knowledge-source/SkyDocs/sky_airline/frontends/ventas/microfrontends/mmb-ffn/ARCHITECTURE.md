# mmb-ffn
> Versión: 1.0.0 | Última actualización: 07-07-2026

Microfrontend para **agregar el FFN (Frequent Flyer Number)** a los pasajeros de
una reserva ya comprada, dentro de *Manage My Booking* (MMB). Permite al pasajero
cargar su número de viajero frecuente post-compra; el MFE recupera la reserva,
muestra los pasajeros y envía el FFN para actualizarlo en Sabre.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me monta**: shell/root-config de MMB (single-spa)
- **Llamo a** (vía `services/`): reservation-service (`/v1/reservation`), sws-passenger-service (actualiza FFN → `sws-passenger-il`), ffn-service

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 3 |
| MFE | single-spa-vue |
| UI | ant-design-vue + `@ant-design/icons-vue` |
| Ruteo | vue-router |
| i18n | vue-i18n |
| HTTP | Axios (`axiosInstance.js`) |
| Package name | `@skyairline/mmb-ffn` |

---

## Estructura principal

```
src/
├── components/
│   ├── ffn-form.vue            # formulario de carga de FFN
│   └── passenger-ffn-item.vue  # item por pasajero
├── services/
│   ├── reservation-service.js  # GET /v1/reservation
│   ├── sws-passenger-service.js# actualiza FFN (→ sws-passenger-il)
│   ├── ffn-service.js          # lógica FFN
│   └── axiosInstance.js
└── utils/ · lang/ · assets/
```

---

## Servicios consumidos

| Servicio | Endpoint | Uso |
|----------|----------|-----|
| Reservation | `GET /v1/reservation` | Recupera la reserva y sus pasajeros |
| SWS Passenger | (→ `sws-passenger-il` `POST /update-ffn`) | Actualiza el FFN en Sabre |

---

## Flujo principal

```
1. El shell MMB monta el MFE (single-spa)
2. reservation-service → GET /v1/reservation (pasajeros de la reserva)
3. Usuario carga el FFN por pasajero (ffn-form / passenger-ffn-item)
4. sws-passenger-service → actualiza el FFN (sws-passenger-il → Sabre)
5. Confirma la actualización
```

---

## Setup local

```bash
npm install
npm run serve
```

---

## Notas especiales

- Backend asociado: `sws-passenger-il` (capa de integración con Sabre para el `POST /update-ffn`).

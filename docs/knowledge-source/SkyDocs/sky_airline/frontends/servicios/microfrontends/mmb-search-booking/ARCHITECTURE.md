# mmb-search-booking
> Versión: 3.9.0 | Última actualización: 07-07-2026

Microfrontend de **búsqueda de reserva** en *Manage My Booking* (MMB). Es la
entrada al área de gestión: el pasajero busca su reserva (por PNR/apellido u
otros criterios) y, al encontrarla, el sistema la recupera y lo lleva al
dashboard de MMB para gestionarla.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me monta**: shell `mmb` (single-spa)
- **Llamo a** (vía `services/`): `get-reservation-bff` (recupera la reserva), servicing-city-code-ms (`/v1/servicing/city`), aeropathways (`/v1/aeropathways`), sky-plus feature flag (`/v1/sky-plus-feature-flag/check`), airports
- **Siguiente paso**: al recuperar la reserva → `mmb-dashboard`

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 3 |
| MFE | single-spa-vue |
| UI | ant-design-vue |
| Ruteo | vue-router |
| i18n | vue-i18n |
| HTTP | Axios (`axiosInstance.js`) |
| Package name | `@skyairline/mmb-search-booking` |

---

## Estructura principal

```
src/
├── components/       # formulario de búsqueda + resultados
├── services/
│   ├── get-reservation-bff.js       # recupera la reserva
│   ├── servicing-city-code-ms.js    # /v1/servicing/city
│   ├── sky-plus-feature-flag.js     # /v1/sky-plus-feature-flag/check
│   ├── airports.js · axiosInstance.js
├── utils/ · lang/
```

---

## Servicios / endpoints consumidos

| Servicio | Endpoint | Uso |
|----------|----------|-----|
| `get-reservation-bff` | (reservation) | Recupera la reserva por criterio de búsqueda |
| Aeropathways | `/v1/aeropathways` | Rutas/itinerario |
| servicing-city-code-ms | `/v1/servicing/city` | Ciudades de servicio |
| sky-plus feature flag | `/v1/sky-plus-feature-flag/check` | Habilita features SKY+ |

---

## Flujo principal

```
1. El shell mmb monta el MFE (single-spa)
2. Usuario ingresa PNR/apellido (formulario de búsqueda)
3. services/get-reservation-bff → recupera la reserva unificada
4. sky-plus-feature-flag → habilita opciones según SKY+
5. Reserva encontrada → navega a mmb-dashboard
```

---

## Setup local

```bash
npm install
npm run serve
```

---

## Notas especiales

- Es el **primer paso** del flujo MMB; su backend de lectura es `get-reservation-bff`.

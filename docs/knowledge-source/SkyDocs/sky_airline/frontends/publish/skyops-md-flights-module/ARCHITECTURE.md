# skyops-md-flights-module
> Versión: 1.4.5 | Última actualización: 14-07-2026

Microfrontend de **datos maestros de Vuelos** del backoffice operacional **SkyOps**. Permite consultar y administrar los vuelos y sus datos asociados: **carriers** (operadores), **estaciones/aeropuertos** (con direcciones), **timezones** y los **legs** provenientes del sistema **PDC**. Es un módulo `single-spa` montado en el shell de SkyOps y una pieza central del maestro operacional.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell/root-config de **SkyOps** (single-spa). `baseURL` + `X-API-Key` inyectadas al cliente REST compartido.
- **Yo llamo (HTTP)**: backend de datos maestros de SkyOps, incluyendo endpoints **PDC** que exponen los datos sincronizados por `pdc-extractor-job`:
  - `flights` — `/v1/flight/find`, `/findById`, `/v1/pdc/leg`
  - `stations` — `/v1/station/find`, `/v1/pdc/station`, `/v1/station/address/create|update`
  - `flight-carriers` — `/v1/flightCarrier/find`, `/findById`, `/create`, `/update`
  - `timezones` — `/v1/timezone/find`, `/v1/pdc/timezone`
- **Relacionado con**: `pdc-extractor-job` (fuente de legs/stations/timezones PDC), resto de `skyops-md-*`.

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| MFE | **single-spa** (`@skyairline/skyops-md-flights-module`, publicable) |
| HTTP | Axios — cliente compartido (baseURL + `X-API-Key` inyectados) |
| Estado | Vuex modular |

---

## Endpoints consumidos

| Grupo | Endpoints |
|-------|-----------|
| `flights` | `POST /v1/flight/find`, `/v1/flight/findById`, `/v1/pdc/leg` |
| `stations` | `POST /v1/station/find`, `/v1/pdc/station`, `/v1/station/address/create`, `/update` |
| `flight-carriers` | `POST /v1/flightCarrier/find`, `/findById`, `/create`, `/update` |
| `timezones` | `POST /v1/timezone/find`, `/v1/pdc/timezone` |

---

## Estructura principal

```
src/lib-components/
├── api/
│   ├── client.ts
│   ├── flights/flights.requests.ts
│   ├── stations/stations.requests.ts
│   ├── flight-carriers/flight-carriers.requests.ts
│   └── timezones/timezones.requests.ts
├── store/ · views/ · components/ · lang/
```

---

## Flujo principal

```
1. El shell de SkyOps monta el MFE (baseURL + X-API-Key)
2. Consulta vuelos (/v1/flight/find) y legs PDC (/v1/pdc/leg)
3. Administra carriers/stations/timezones (find/create/update)
4. Las estaciones/timezones/legs PDC provienen del sync de pdc-extractor-job
```

---

## Notas especiales

- **Puente con PDC**: expone endpoints `/v1/pdc/*` (leg, station, timezone) → consume el maestro que `pdc-extractor-job` extrae de MSSQL y publica por RabbitMQ. Documentar el linaje del dato.
- **Config inyectada por el shell** (sin `.env` propio).
- Familia `skyops-md-*`, patrón `lib-components` + cliente REST compartido.

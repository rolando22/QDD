# skyops-md-weightbalance-module
> Versión: 1.2.8 | Última actualización: 14-07-2026

Microfrontend de **Weight & Balance (peso y balance)** del backoffice operacional **SkyOps**. Permite al despachador calcular y gestionar el peso y balance de la aeronave para el despacho de un vuelo: selección de aeronave y vuelo, límites de performance, recálculo de W&B y generación del **manifiesto** (loadsheet). Se integra con los datos maestros de aeronaves, tripulación, estaciones y pilotos de SkyOps. Es un módulo `single-spa` que se monta dentro del shell de SkyOps.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell/root-config de **SkyOps** (single-spa). Recibe en runtime la `baseURL` del backend W&B y una `X-API-Key` (inyectadas al crear el cliente REST compartido).
- **Yo llamo (HTTP)**: backend de **Weight & Balance** (SkyOps operaciones de vuelo), agrupado por sub-clientes:
  - `newFlight` / `flightOperationsManager` — vuelos y operación de vuelo
  - `crews` / `pilot` — tripulación y pilotos
  - `station` — estaciones/aeropuertos
  - `config` / `platform` — configuración y plataforma
  - `inksr` — integración INK/SR
- **Hermano de**: `ops-dowdoi-simulator-module` y demás `skyops-md-*` (aircrafttypes, aircrafts, crew, flights, managers, config, notifications, flight-assignment).

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2.6 + Composition/Options API |
| MFE | **single-spa** (`@skyairline/skyops-md-weightbalance-module`, publicable) |
| Estado | Vuex modular (`store/modules`: aircrafts, weight-balance, flight) |
| HTTP | Axios — cliente compartido `WeightBalanceModuleRestClient` (baseURL + `X-API-Key` inyectados) |
| UI | vue-good-table, vue-form-wizard, vue-chartjs, vue-html2canvas (export de loadsheet), vue-i18n |
| Serve dev | `vue-cli-service serve dev/serve.ts` |

---

## Endpoints del backend W&B consumidos

Definidos en `src/lib-components/api/requests.ts`:

| Endpoint | Uso |
|----------|-----|
| `POST /v1/aircraft/find` | Buscar aeronave |
| `POST /v1/flight/findById` | Obtener vuelo por id |
| `POST /v1/flight/listIataOrigin` · `listIataDestinationObj` | Orígenes/destinos IATA |
| `POST /v1/flight/update` | Actualizar limitaciones de performance |
| `POST /v1/wbrecalc` | Recalcular weight & balance |
| `POST /v1/manifest/request` | Solicitar/generar manifiesto (loadsheet) |

> Sub-clientes adicionales en `api/{crews,pilot,station,config,platform,flightOperationsManager,inksr,newFlight}/requests.ts` para datos maestros operacionales.

---

## Estructura principal

```
src/lib-components/
├── api/
│   ├── client.ts          # WeightBalanceModuleRestClient (axios; baseURL + X-API-Key)
│   ├── requests.ts        # endpoints W&B (/v1/aircraft, /v1/flight, /v1/wbrecalc, /v1/manifest)
│   └── {crews,pilot,station,config,platform,flightOperationsManager,inksr,newFlight}/  # sub-clientes
├── store/
│   ├── index.ts, actions.ts, mutations.ts, types.ts
│   └── modules/           # aircrafts.ts, weight-balance.ts, flight.ts
├── views/                 # pantallas del módulo
├── components/            # componentes de W&B
├── schema/ · rules/ · enums/ · utils/ · lang/
```

---

## Flujo principal

```
1. El shell de SkyOps monta el MFE y setea baseURL + X-API-Key en el cliente REST
2. Despachador busca vuelo (/v1/flight/findById) y aeronave (/v1/aircraft/find)
3. Carga datos maestros (crew/pilot/station/config) vía sub-clientes
4. Ajusta limitaciones de performance (/v1/flight/update)
5. Recalcula W&B (/v1/wbrecalc) → store weight-balance
6. Genera manifiesto/loadsheet (/v1/manifest/request) → export (html2canvas)
```

---

## Notas especiales

- **Config inyectada por el shell**: no tiene `.env` propio; `baseURL` y `X-API-Key` llegan del root-config de SkyOps al instanciar `WeightBalanceModuleRestClient`. Para valores reales por entorno, ver el shell SkyOps / `configuration-qa-k8s`.
- **Publicable** (`frontends/publish`): se distribuye como paquete npm `@skyairline/*` y se consume vía import-map en el shell.
- Parte de la familia `skyops-md-*`; comparte patrón de cliente REST y estructura `lib-components` con los otros módulos del backoffice operacional.

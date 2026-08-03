# skyops-md-flight-assignment-module
> Versión: 1.0.7 | Última actualización: 14-07-2026

Microfrontend de **asignación de vuelos a EOV (Flight Operations Manager)** del backoffice operacional **SkyOps**. Permite buscar vuelos y asignarlos/actualizar su **EOV** (encargado de operaciones de vuelo responsable del despacho). Consulta los vuelos por EOV y actualiza la asignación. Es un módulo `single-spa` montado en el shell de SkyOps.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell/root-config de **SkyOps** (single-spa). `baseURL` + `X-API-Key` inyectadas.
- **Yo llamo**: backend operacional de SkyOps, mezclando **GraphQL y REST**:
  - `flightsByEov` (GraphQL query, `v1/flight/flightsByEov`) — vuelos por EOV con paginación
  - `v1/flight/updateEov` — actualizar el EOV asignado a un vuelo
  - `v1/flightoperationsmanager/findAll` (GraphQL `flightOperationManagerEOV`) — listado de EOVs
- **Relacionado con**: `skyops-md-flights-module`, `skyops-md-managers-module` (managers/EOVs).

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| MFE | **single-spa** (`@skyairline/skyops-md-flight-assignment-module`, publicable) |
| API | **GraphQL** (queries `flightsByEov`, `flightOperationManagerEOV`) + REST |
| HTTP | Axios — cliente compartido (baseURL + `X-API-Key` inyectados) |
| Estado | Vuex (`store/modules/flights.ts`) |

---

## Endpoints / queries consumidos

| Operación | Tipo | Uso |
|-----------|------|-----|
| `flightsByEov` (`v1/flight/flightsByEov`) | GraphQL query | Vuelos por EOV (paginado: eovId, flightNumber, flightDate) |
| `v1/flight/updateEov` | REST | Actualizar el EOV asignado a un vuelo |
| `flightOperationManagerEOV` (`v1/flightoperationsmanager/findAll`) | GraphQL | Lista de EOVs (managers de operación) |

---

## Estructura principal

```
src/lib-components/
├── api/
│   ├── client.ts
│   └── requests.ts       # queries GraphQL + endpoints REST (EOV)
├── store/modules/flights.ts
├── views/flight-assignment.vue
```

---

## Flujo principal

```
1. El shell de SkyOps monta el MFE (baseURL + X-API-Key)
2. Carga la lista de EOVs (flightOperationManagerEOV)
3. Busca vuelos por EOV/fecha/número (flightsByEov, GraphQL)
4. Asigna/actualiza el EOV de un vuelo (v1/flight/updateEov)
```

---

## Notas especiales

- **EOV = Flight Operations Manager**: el módulo asigna el responsable de operación al vuelo, no "aeronave/tripulación" (corrige el doc previo — eso es de otros `skyops-md-*`).
- **GraphQL + REST mezclados**: usa queries GraphQL para consulta y REST para el update.
- **Config inyectada por el shell**. Familia `skyops-md-*`; complementa a `skyops-md-managers-module`.

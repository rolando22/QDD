# skyops-reports-documents-module
> Versión: 1.0.18 | Última actualización: 14-07-2026

Microfrontend de **reportes y documentos operacionales** del backoffice **SkyOps**. Permite al personal de operaciones generar y consultar reportes de vuelo y documentos de despacho, y auditar la actividad del sistema mediante **logs de usuarios, logs de sistema y logs JSI**. Se apoya en los datos de vuelo/weight-balance de SkyOps. Es un módulo `single-spa` montado dentro del shell de SkyOps.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell/root-config de **SkyOps** (single-spa). `baseURL` + `X-API-Key` inyectadas al cliente REST compartido.
- **Yo llamo (HTTP)**: backend operacional de SkyOps, agrupado por:
  - `report` — reportes de vuelo (`/v1/flight/findById`, `/v1/flight/listIataOrigin`)
  - `users-logs`, `system-logs`, `jsi-logs` — auditoría de logs (usuarios, sistema, JSI)
- **Relacionado con**: `skyops-md-weightbalance-module` (comparte store `weight-balance`) y el resto de `skyops-*`.

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2.6 |
| MFE | **single-spa** (`@skyairline/skyops-reports-documents-module`, publicable) |
| Estado | Vuex modular (`store/modules`: jsi, flights, weight-balance, portal, app) |
| HTTP | Axios — cliente compartido (baseURL + `X-API-Key` inyectados) |
| Serve dev | `vue-cli-service serve dev/serve.ts` |

---

## Endpoints / grupos de API

| Grupo | Endpoints | Uso |
|-------|-----------|-----|
| `report` | `POST /v1/flight/findById`, `/v1/flight/listIataOrigin` | Reportes de vuelo por id / orígenes IATA |
| `users-logs` | `api/users-logs` | Auditoría de acciones de usuarios |
| `system-logs` | `api/system-logs` | Logs del sistema |
| `jsi-logs` | `api/jsi-logs` | Logs JSI (integración/operación) |

---

## Estructura principal

```
src/lib-components/
├── api/
│   ├── client.ts             # cliente axios (baseURL + X-API-Key)
│   ├── report/               # reportes de vuelo
│   ├── users-logs/ · system-logs/ · jsi-logs/   # auditoría
├── store/modules/            # jsi, flights, weight-balance, portal, app
├── views/ · components/      # pantallas de reportes/documentos
└── lang/ · utils/
```

---

## Flujo principal

```
1. El shell de SkyOps monta el MFE (baseURL + X-API-Key)
2. Usuario elige reporte de vuelo → /v1/flight/findById (+ listIataOrigin para filtros)
3. Se renderiza el reporte/documento operacional
4. Para auditoría, consulta users-logs / system-logs / jsi-logs
```

---

## Notas especiales

- **Config inyectada por el shell**: sin `.env` propio; `baseURL` + `X-API-Key` del root-config SkyOps.
- **Doble propósito**: reportes/documentos de vuelo + auditoría de logs (users/system/JSI) — no sólo "manifiestos".
- Familia `skyops-*`, patrón `lib-components` + cliente REST compartido. Comparte el store `weight-balance` con el módulo de peso y balance.

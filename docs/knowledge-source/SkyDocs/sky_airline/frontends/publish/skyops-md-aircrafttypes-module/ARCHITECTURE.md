# skyops-md-aircrafttypes-module
> Versión: 1.1.0 | Última actualización: 14-07-2026

Microfrontend de **datos maestros de Tipos de Aeronave** (Aircraft Types) del backoffice operacional **SkyOps**. Permite crear, buscar, ver y actualizar los tipos de aeronave (modelo, configuración, límites) y ejecutar el **cálculo de centro de gravedad (CG)** e índice asociado a un tipo — insumo clave para el peso y balance. Es un módulo `single-spa` que se monta dentro del shell de SkyOps.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell/root-config de **SkyOps** (single-spa). `baseURL` + `X-API-Key` inyectadas al crear el cliente REST compartido.
- **Yo llamo (HTTP)**: backend de datos maestros de aeronaves de SkyOps:
  - `/v1/aircraftType/find`, `/findById`, `/create`, `/update` (grupo `aircrafttypes`)
  - `/v1/aircraft/find` (grupo `aircrafts`)
  - `/v1/aircrafttypecgcalc/calc-cg`, `/calc-index` (grupo `aircrafttypescgcalc` — cálculo de CG e índice)
- **Relacionado con**: `skyops-md-weightbalance-module` (consume estos tipos/CG), `skyops-md-aircrafts-module`, y el `aircraft-type-ms` operacional.

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2.6 |
| MFE | **single-spa** (`@skyairline/skyops-md-aircrafttypes-module`, publicable) |
| Estado | Vuex modular (`store/modules/list.ts`) |
| HTTP | Axios — cliente compartido (baseURL + `X-API-Key` inyectados) |
| UI | vue-chartjs, vue-good-table, vue-form-wizard, vue-i18n |
| Serve dev | `vue-cli-service serve dev/serve.ts` |

---

## Endpoints del backend consumidos

| Endpoint | Grupo | Uso |
|----------|-------|-----|
| `POST /v1/aircraftType/find` · `/findById` | aircrafttypes | Listar / obtener tipo de aeronave |
| `POST /v1/aircraftType/create` · `/update` | aircrafttypes | Alta / edición de tipo |
| `POST /v1/aircraft/find` | aircrafts | Buscar aeronaves |
| `POST /v1/aircrafttypecgcalc/calc-cg` | aircrafttypescgcalc | Calcular centro de gravedad |
| `POST /v1/aircrafttypecgcalc/calc-index` | aircrafttypescgcalc | Calcular índice de CG |

---

## Estructura principal

```
src/lib-components/
├── api/
│   ├── client.ts                 # cliente axios (baseURL + X-API-Key)
│   ├── aircrafttypes/requests.ts # find, findById, create, update
│   ├── aircrafts/requests.ts     # find
│   └── aircrafttypescgcalc/requests.ts # calc-cg, calc-index
├── store/modules/list.ts         # estado de listado de tipos
├── views/ · components/          # ABM + cálculo CG
└── lang/ · utils/ · enums/
```

---

## Flujo principal

```
1. El shell de SkyOps monta el MFE y setea baseURL + X-API-Key
2. Usuario lista tipos (/v1/aircraftType/find) → store list
3. Crea/edita un tipo (/v1/aircraftType/create|update)
4. Ejecuta cálculo de CG e índice (/v1/aircrafttypecgcalc/calc-cg|calc-index)
5. Los datos alimentan weight & balance (skyops-md-weightbalance-module)
```

---

## Notas especiales

- **Config inyectada por el shell**: sin `.env` propio; `baseURL` + `X-API-Key` llegan del root-config SkyOps. Valores reales por entorno en el shell / `configuration-qa-k8s`.
- **Cálculo de CG** es la diferencia clave frente a un CRUD simple: expone `calc-cg`/`calc-index`, insumo directo del módulo de peso y balance.
- Familia `skyops-md-*`, patrón `lib-components` + cliente REST compartido. Análogo operacional de `aircraft-type-ms`.

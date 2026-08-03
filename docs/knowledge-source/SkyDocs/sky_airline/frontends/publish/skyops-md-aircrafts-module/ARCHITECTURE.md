# skyops-md-aircrafts-module
> Versión: 1.1.0 | Última actualización: 14-07-2026

Microfrontend de **datos maestros de Aeronaves** (aircraft individuales / matrículas de la flota) del backoffice operacional **SkyOps**. Permite crear, buscar, ver y actualizar las aeronaves de la flota y su tipo asociado. Complementa a `skyops-md-aircrafttypes-module` (tipos) trabajando sobre las **colas/aeronaves concretas**. Es un módulo `single-spa` montado en el shell de SkyOps.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell/root-config de **SkyOps** (single-spa). `baseURL` + `X-API-Key` inyectadas.
- **Yo llamo (HTTP)**:
  - `aircrafts` — `/v1/aircraft/find`, `/findById`, `/create`, `/update`; `/v1/aircraftType/find`, `/update`
  - `flights` — `/v1/flight/find`
- **Relacionado con**: `skyops-md-aircrafttypes-module` (tipos + CG), `skyops-md-flights-module`.

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| MFE | **single-spa** (`@skyairline/skyops-md-aircrafts-module`, publicable) |
| HTTP | Axios — cliente compartido (baseURL + `X-API-Key` inyectados) |
| Estado | Vuex modular (`store/modules/list.ts`) |

---

## Endpoints consumidos

| Endpoint | Uso |
|----------|-----|
| `POST /v1/aircraft/find` · `/findById` | Listar / obtener aeronave |
| `POST /v1/aircraft/create` · `/update` | Alta / edición de aeronave |
| `POST /v1/aircraftType/find` · `/update` | Tipo de aeronave asociado |
| `POST /v1/flight/find` | Vuelos (referencia) |

---

## Estructura principal

```
src/lib-components/
├── api/
│   ├── client.ts
│   ├── aircrafts/requests.ts   # find, findById, create, update (+ aircraftType)
│   └── flights/requests.ts     # find
├── store/modules/list.ts
├── views/ · components/ · lang/
```

---

## Flujo principal

```
1. El shell de SkyOps monta el MFE (baseURL + X-API-Key)
2. Lista aeronaves (/v1/aircraft/find) → store list
3. Crea/edita una aeronave (/v1/aircraft/create|update), asociando su tipo
```

---

## Notas especiales

- **Aircraft ≠ Aircraft Type**: este módulo administra las **aeronaves concretas** (matrículas); el de tipos (`skyops-md-aircrafttypes-module`) administra los modelos + CG.
- **Config inyectada por el shell** (sin `.env` propio).
- Familia `skyops-md-*`, patrón `lib-components` + cliente REST compartido.

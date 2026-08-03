# skyops-md-managers-module
> Versión: 1.0.24 | Última actualización: 14-07-2026

Microfrontend de **datos maestros de Managers (Flight Operations Managers / EOV)** del backoffice operacional **SkyOps**. Permite el ABM completo de los **encargados de operaciones de vuelo (EOV)**: crear, listar, ver, editar y eliminar, asociándolos a tipos de aeronave y a su ámbito geográfico (países/ciudades). Es el maestro que consume `skyops-md-flight-assignment-module` para asignar vuelos a un EOV. Módulo `single-spa` del shell de SkyOps.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell/root-config de **SkyOps** (single-spa). `baseURL` + `X-API-Key` inyectadas.
- **Yo llamo (HTTP)** (`requests.ts`):
  - `/v1/flightoperationsmanager/find`, `/findById`, `/create`, `/update`, `/delete` — ABM de EOVs
  - `/v1/aircraftType/find` — tipos de aeronave asociables
  - `/v1/station/countries/find`, `/v1/station/cities/find` — ámbito geográfico
- **Consumido por**: `skyops-md-flight-assignment-module` (asigna vuelos a estos EOVs).

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| MFE | **single-spa** (`@skyairline/skyops-md-managers-module`, publicable) |
| HTTP | Axios — cliente compartido (baseURL + `X-API-Key` inyectados) |

---

## Endpoints consumidos

| Endpoint | Uso |
|----------|-----|
| `POST /v1/flightoperationsmanager/find` · `/findById` | Listar / obtener EOV |
| `POST /v1/flightoperationsmanager/create` · `/update` · `/delete` | ABM de EOV |
| `POST /v1/aircraftType/find` | Tipos de aeronave asociables al EOV |
| `POST /v1/station/countries/find` · `/v1/station/cities/find` | Ámbito geográfico (país/ciudad) |

---

## Estructura principal

```
src/lib-components/
├── api/
│   ├── client.ts
│   └── requests.ts       # ABM flightoperationsmanager + aircraftType + stations
├── store/ · views/ · components/ · lang/
```

---

## Flujo principal

```
1. El shell de SkyOps monta el MFE (baseURL + X-API-Key)
2. Lista EOVs (/v1/flightoperationsmanager/find)
3. Crea/edita un EOV asociando tipos de aeronave y país/ciudad
4. El EOV creado queda disponible para skyops-md-flight-assignment-module
```

---

## Notas especiales

- **"Managers" = EOV** (Flight Operations Managers): es el maestro de los responsables de despacho, con su ABM completo (incluye delete).
- **Config inyectada por el shell**. Par de `skyops-md-flight-assignment-module`.
- Familia `skyops-md-*`, patrón `lib-components` + cliente REST compartido.

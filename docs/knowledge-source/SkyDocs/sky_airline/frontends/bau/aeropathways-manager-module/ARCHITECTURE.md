# aeropathways-manager-module
> Versión: 1.0.0 | Última actualización: 14-07-2026

Microfrontend del backoffice interno **SkyIn/BAU** para administrar la **red de rutas y aeropuertos (aeropathways)** y las **campañas de banner de vuelo**. Permite gestionar aeropuertos, rutas (pares origen-destino) y las campañas de banners que se muestran asociadas a vuelos/rutas. Es un módulo `single-spa` montado en el shell de SkyIn.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell del backoffice **SkyIn** (single-spa / import-map).
- **Yo llamo (HTTP)** (`src/api/`):
  - `/v2/airports`, `/v2/airports/:iata` — aeropuertos
  - `/v2/routes`, `/v2/routes/:id` — rutas (aeropathways)
  - `/v1/banner-campaigns` — campañas de banner de vuelo
- **Relacionado con**: `app-skyin-routers` (consumo de la config de rutas).

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue + TypeScript |
| MFE | **single-spa** (`@skyin/aeropathways-manager-module`, import-map) |
| HTTP | Axios (`api/axios-instance.ts`) |
| Testing | tests unitarios de los clientes API (`*.test.ts`) |
| Router | vue-router (`/aeropathways`) |

---

## Endpoints consumidos

| Método | Endpoint | Uso |
|--------|----------|-----|
| `GET` | `/v2/airports` · `/v2/airports/:iata` | Aeropuertos (listar / por IATA) |
| `GET/POST/PUT` | `/v2/routes` · `/v2/routes/:id` | ABM de rutas (aeropathways) |
| — | `/v1/banner-campaigns` | Campañas de banner de vuelo |

---

## Estructura principal

```
src/
├── api/
│   ├── airports.ts        # /v2/airports
│   ├── routes.ts, getRoutes.ts  # /v2/routes
│   ├── bannerCampaigns.ts # /v1/banner-campaigns
│   ├── axios-instance.ts, types.ts
├── views/
│   ├── AeropathwaysManager.vue           # rutas/aeropuertos
│   └── FlightBannerCampaignsManager.vue  # banners
├── store/ · router/ (/aeropathways) · dto/
```

---

## Flujo principal

```
1. Shell SkyIn monta el MFE en /aeropathways
2. Gestiona aeropuertos (/v2/airports) y rutas (/v2/routes)
3. Configura banner campaigns por vuelo (/v1/banner-campaigns)
```

---

## Notas especiales

- **Doble función**: red de rutas (aeropathways) + campañas de banner de vuelo. La descripción previa omitía los banners.
- **Scope `@skyin`** (backoffice interno). Par de `app-skyin-routers`.
- Tiene **tests de los clientes API** (`airports.test.ts`, `routes.test.ts`) — buen ejemplo de cobertura en un MFE.

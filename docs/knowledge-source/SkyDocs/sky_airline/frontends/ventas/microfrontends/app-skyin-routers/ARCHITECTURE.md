# app-skyin-routers
> Versión: 1.0.0 (Vue 3) | Última actualización: 14-07-2026

Microfrontend del backoffice interno **SkyIn** para consultar la **red de rutas/aeropuertos (aeropathways)**. Muestra el listado de aeropuertos y rutas provenientes de `aero-path-ways-ms`, para consulta y selección dentro de los flujos de SkyIn. Es un módulo `single-spa` (Vue 3) que usa el design system corporativo de Sky.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell del backoffice **SkyIn** (single-spa, soporta Parcels).
- **Yo llamo (HTTP)**:
  - `aero-path-ways-ms` (`VUE_APP_AERO_PATH_WAYS_MS_URL`, subscription key) — `/v1/aeropathways` (aeropuertos/rutas).
- **Relacionado con**: `aeropathways-manager-module` (administra lo que este consulta).

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | **Vue 3** |
| MFE | **single-spa** (`@skyairline/app-skyin-routers`, soporta Parcels) |
| Diseño | Atomic Design (`atoms`/`molecules`/`organisms`) + design system Sky |
| HTTP | Axios (`api/aero-path-ways-ms-requests.ts`) vía APIM |
| Estado | store (`store/interfaces`) |

---

## Endpoints consumidos

| Método | Endpoint | Servicio | Uso |
|--------|----------|----------|-----|
| `GET` | `/v1/aeropathways` | aero-path-ways-ms | Aeropuertos / rutas |

---

## Estructura principal

```
src/
├── api/aero-path-ways-ms-requests.ts   # /v1/aeropathways
├── views/AirportListView.vue           # listado de aeropuertos/rutas
├── components/ (atoms/molecules/organisms)
├── composables/ · constants/ · models/ · types/ · store/ · lang/
```

---

## Flujo principal

```
1. Shell SkyIn monta el MFE (single-spa)
2. Consulta aeropuertos/rutas (/v1/aeropathways, aero-path-ways-ms)
3. Renderiza AirportListView para consulta/selección
```

---

## Notas especiales

- **Consulta, no administración**: la superficie actual (AirportListView + un solo cliente) es de **lectura** de la red; la administración vive en `aeropathways-manager-module`. Corrige "administración de rutas" del doc previo.
- **Vue 3** (a diferencia de la mayoría de MFEs Vue 2 del ecosistema) — usa el design system corporativo.
- Scope `@skyairline`, familia SkyIn.

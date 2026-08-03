# skyin-adp-module
> Versión: (module) | Última actualización: 07-07-2026

Módulo de **backoffice ADP** (SKYIN) — administración de datos de vuelos y estaciones
(aeropuertos/estaciones operativas). Librería Vue embebible para crear/editar y
listar la información de vuelos y estaciones que consume el resto del ecosistema
operacional.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: el portal SKYIN (operaciones)
- **Llamo a** (vía `api/`): `flightsRequest` (vuelos), `stationsRequests` (estaciones)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| Empaquetado | Librería (rollup) |
| Estado | Vuex |
| UI | bootstrap-vue |
| Package name | `@skyairline/skyin-adp` |

---

## Estructura principal

```
src/
├── AdpModule.vue
├── components/
│   ├── MainSection.vue · MainSectionTitle.vue
│   ├── Table.vue · CreateForm.vue · EditForm.vue
├── api/
│   ├── flightsRequest.ts · stationsRequests.ts
```

---

## Capacidades

| Área | Detalle |
|------|---------|
| Vuelos | Crear/editar/listar vuelos (`flightsRequest`) |
| Estaciones | Crear/editar/listar estaciones/aeropuertos (`stationsRequests`) |

---

## Flujo principal

```
1. El portal SKYIN embebe @skyairline/skyin-adp
2. Table → lista vuelos/estaciones
3. CreateForm / EditForm → alta/edición (flightsRequest / stationsRequests)
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- Administración de datos operacionales (vuelos + estaciones). Se relaciona con `airport-route-ms` (catálogo de aeropuertos/rutas).
- Herramienta interna (SKYIN).

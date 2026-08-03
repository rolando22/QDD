# skyin-charters-module
> Versión: (module) | Última actualización: 07-07-2026

Módulo de **backoffice de vuelos charter** (SKYIN). Librería Vue embebible para
gestionar las ventas de vuelos chárter (vuelos privados/contratados fuera de la
malla regular): listar chárters, filtrar por vuelo y administrar sus ventas.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: el portal SKYIN (ventas chárter)
- **Llamo a** (vía `api/`): `charter-sales`

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| Empaquetado | Librería (rollup) |
| Estado | Vuex |
| UI | bootstrap-vue |
| Package name | `@skyairline/skyin-charters` |

---

## Estructura principal

```
src/
├── charter-module.vue
├── components/
│   ├── CharterTable.vue · FlightFilters.vue
├── api/
│   └── charter-sales.ts
```

---

## Capacidades

| Área | Detalle |
|------|---------|
| Chárters | Listado y gestión de ventas chárter (`CharterTable`, `charter-sales`) |
| Filtros | Por vuelo (`FlightFilters`) |

---

## Flujo principal

```
1. El portal SKYIN embebe @skyairline/skyin-charters
2. FlightFilters → filtra por vuelo
3. CharterTable → lista/gestiona ventas chárter (charter-sales)
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- Canal de **vuelos chárter** (contratados), separado de la venta regular.
- Herramienta interna (SKYIN).

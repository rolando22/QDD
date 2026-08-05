# skyin-credit-line-module
> Versión: (module) | Última actualización: 07-07-2026

Módulo de **backoffice de línea de crédito** (SKYIN). Librería Vue embebible para
administrar la línea de crédito de los clientes: alta/edición de clientes, gestión
del cupo y reportes. Es el frontend de la línea de crédito del wallet/corporativo.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: el portal SKYIN
- **Llamo a** (vía `api/`): `client`, `credit-line`
- **Backend**: [`wallet-credit-line-ms`](../../../integraciones/microservicio/mdp/wallet-credit-line-ms/ARCHITECTURE.md) / [`wallet-credit-line-bff`](../../../integraciones/microservicio/shared/wallet-credit-line-bff/ARCHITECTURE.md) / `business-credit-line`

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| Empaquetado | Librería (rollup) |
| Estado | Vuex |
| UI | bootstrap-vue |
| Package name | `@skyairline/skyin-credit-line` |

---

## Estructura principal

```
src/
├── skyin-credit-line-module.vue
├── components/
│   ├── ClientForm.vue · ClientFormFields.vue · report.vue
├── api/
│   ├── client.ts · credit-line.ts
```

---

## Capacidades

| Área | Detalle |
|------|---------|
| Clientes | Alta/edición (`ClientForm`) |
| Cupo | Gestión de la línea de crédito (`credit-line`) |
| Reportes | `report.vue` |

---

## Flujo principal

```
1. El portal SKYIN embebe @skyairline/skyin-credit-line
2. ClientForm → alta/edición de cliente con línea de crédito
3. api/credit-line → wallet-credit-line-ms (recalcula disponible)
4. report → reporte de líneas de crédito
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- Frontend de `wallet-credit-line-ms`/`-bff` y `business-credit-line`.
- Herramienta interna (SKYIN).

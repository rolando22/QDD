# skyin-reacomodation-module
> Versión: 0.0.71 | Última actualización: 07-07-2026

Módulo de **backoffice de reacomodación de pasajeros** (SKYIN). Librería Vue 2
embebible con la que operaciones gestiona las **disrupciones** (cancelaciones/
cambios de vuelo): ve los pasajeros afectados, define la redistribución
(rearrangement), ejecuta acciones de reacomodación y exporta reportes. Es el
frontend operativo sobre la cadena de afectaciones (`register-affectation-bl`).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: el portal SKYIN (operaciones)
- **Llamo a** (vía `api/`): `bff-reacomodation`, `order-reaccommodation-bl`, `order-reacomodation`, reportes de reacomodación
- **Upstream de datos**: `register-affectation-bl` (afectaciones), Sabre (trip-search)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| Empaquetado | Librería (rollup) |
| Estado | Vuex |
| UI | bootstrap-vue + `vue2-daterange-picker` |
| Export | `vue-json-csv` |
| i18n | vue-i18n |
| Package name | `@skyairline/reacomodation-module` |

---

## Estructura principal

```
src/
├── entry.ts / entry.esm.ts / index.ts
├── reacomodation-module.vue
├── views/components/disruptions/
│   ├── Disruptions.vue · List.vue · Filters.vue · Actions.vue
│   ├── Rearrangement.vue           # redistribución de pasajeros
│   ├── PassengersDistribution.vue
│   └── ReportExport.vue
├── api/
│   ├── bff-reacomodation.ts · order-reaccommodation-bl.ts
│   ├── order-reacomodation.ts · sky-reacomodation-report-requests.ts
```

---

## Capacidades

| Área | Detalle |
|------|---------|
| Disrupciones | Lista y filtra vuelos afectados (`Disruptions`, `List`, `Filters`) |
| Reacomodación | Redistribuye pasajeros (`Rearrangement`, `PassengersDistribution`) |
| Acciones | Ejecuta reacomodación (`Actions`) |
| Reportes | Export CSV (`ReportExport`, `sky-reacomodation-report-requests`) |

---

## Flujo principal

```
1. El portal SKYIN embebe @skyairline/reacomodation-module
2. Disruptions → lista vuelos afectados (bff-reacomodation)
3. Operador define Rearrangement / PassengersDistribution
4. Actions → order-reaccommodation-bl ejecuta la reacomodación
5. ReportExport → exporta el resultado
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- Frontend operativo de la **cadena de afectaciones/reacomodación**: `sws-queue-cron` → `register-affectation-bl` → este módulo (acción manual).
- Herramienta interna de operaciones (SKYIN).

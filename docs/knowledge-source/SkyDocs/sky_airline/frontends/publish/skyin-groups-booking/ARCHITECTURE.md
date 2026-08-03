# skyin-groups-booking
> Versión: 1.1.2 | Última actualización: 07-07-2026

Módulo de **backoffice de reservas de grupos** (SKYIN). Librería Vue embebible para
gestionar las reservas grupales (viajes de más de N pasajeros, con tarifas y
condiciones especiales): cotización, gestión y auditoría. Ver
[flujo-backoffice-skyin.md](../../../flujos/flujo-backoffice-skyin.md).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: el portal SKYIN (ventas/grupos)
- **Llamo a** (vía `api/`): `groups-booking-bl`, `shopping-fares` (tarifas)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| Empaquetado | Librería (rollup) |
| Estado | Vuex |
| UI | bootstrap-vue + `vue-json-csv` + vue-meta |
| Package name | `@skyairline/skyin-groups-booking` |

---

## Estructura principal

```
src/
├── groups-booking-module.vue
├── components/
│   ├── RouterViewCard.vue · GroupsBookingAuditList.vue
├── api/
│   ├── groups-booking-bl.ts · shopping-fares.ts · types.ts
```

---

## Capacidades

| Área | Detalle |
|------|---------|
| Grupos | Cotización/gestión de reservas grupales (`groups-booking-bl`) |
| Tarifas | Tarifas del grupo (`shopping-fares`) |
| Auditoría | `GroupsBookingAuditList` + export CSV |

---

## Flujo principal

```
1. El portal SKYIN embebe @skyairline/skyin-groups-booking
2. Cotiza/gestiona la reserva grupal (groups-booking-bl + shopping-fares)
3. GroupsBookingAuditList → auditoría; export CSV
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- Canal de **ventas de grupos** (tarifas/condiciones especiales), operado desde backoffice.
- Herramienta interna (SKYIN).

# skyin-boarding-app-backoffice-module
> Versión: (module) | Última actualización: 07-07-2026

Módulo de **backoffice de la app de embarque** (SKYIN). Librería Vue embebible para
administrar los **dispositivos** de embarque (los equipos de gate/counter que
escanean boarding passes): enrolamiento, listado y filtros. Es la gestión de la
flota de dispositivos de la boarding app.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: el portal SKYIN (operaciones de embarque)
- **Llamo a** (vía `api/`): `client` / `requests` (servicio de dispositivos/enrolamiento de la boarding app)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| Empaquetado | Librería (rollup) |
| Estado | Vuex |
| UI | bootstrap-vue |
| Package name | `@skyairline/skyin-boarding-app-backoffice` |

---

## Estructura principal

```
src/
├── devices-module.vue
├── components/
│   ├── devices-list.vue · FilterEnrollment.vue
├── api/
│   ├── client.ts · requests.ts
```

---

## Capacidades

| Área | Detalle |
|------|---------|
| Dispositivos | Listar dispositivos de embarque (`devices-list`) |
| Enrolamiento | Enrolar/filtrar dispositivos (`FilterEnrollment`) |

---

## Flujo principal

```
1. El portal SKYIN embebe @skyairline/skyin-boarding-app-backoffice
2. devices-list → dispositivos enrolados
3. FilterEnrollment → enrola/gestiona dispositivos de gate/counter
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- Gestiona los **dispositivos físicos** de embarque (no los pasajeros). Parte de la operación de gate.
- Herramienta interna (SKYIN).

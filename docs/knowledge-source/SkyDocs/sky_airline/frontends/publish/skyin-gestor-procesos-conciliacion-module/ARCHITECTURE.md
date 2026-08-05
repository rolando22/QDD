# skyin-gestor-procesos-conciliacion-module
> Versión: (module) | Última actualización: 07-07-2026

Módulo de **gestor de procesos de conciliación** (SKYIN). Librería Vue embebible
para administrar la conciliación de pagos: lanzar y monitorear procesos de
conciliación (automática y manual) entre lo cobrado por las pasarelas y lo
registrado en el wallet. Es la herramienta de cuadratura financiera del backoffice.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: el portal SKYIN (finanzas)
- **Llamo a** (vía `api/`): conciliación automática (`conciliacion.automatica.index`), pagos (`pagos.index`), `sky-gestor-procesos-conciliacion-requests`
- **Relacionado**: `skyin-payments-upload-module` (carga de archivos), `sky-bank-payroll-generation-bl` (conciliación de nóminas)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| Empaquetado | Librería (rollup) |
| Estado | Vuex |
| UI | bootstrap-vue |
| Package name | `@skyairline/skyin-gestor-procesos-conciliacion-module` |

---

## Estructura principal

```
src/
├── gestorProcesosConciliacionModule.vue
├── api/
│   ├── conciliacion.automatica.index.ts · pagos.index.ts
│   └── sky-gestor-procesos-conciliacion-requests.ts
```

---

## Capacidades

| Área | Detalle |
|------|---------|
| Conciliación automática | Lanza/monitorea procesos automáticos |
| Pagos | Cuadra pagos (`pagos.index`) |

---

## Flujo principal

```
1. El portal SKYIN embebe el gestor de conciliación
2. Lanza proceso de conciliación (automática o sobre archivo subido)
3. api/conciliacion.automatica + pagos → cuadra pasarela vs wallet
4. Monitorea el estado del proceso
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- Cierra el ciclo financiero: cuadra lo cobrado por pasarelas contra el wallet. Se apoya en `skyin-payments-upload-module` para los archivos y en `sky-bank-payroll-generation-bl` para las nóminas.
- Herramienta interna (SKYIN).

# skyin-payments-upload-module
> Versión: 0.0.8 | Última actualización: 07-07-2026

Módulo de **carga masiva de pagos** (SKYIN). Librería Vue embebible que permite a
finanzas subir archivos de pagos (por ejemplo, respuestas de banco o lotes de
conciliación) para procesarlos en el wallet. Es la puerta de ingreso batch de
pagos al backoffice.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: el portal SKYIN (finanzas)
- **Llamo a** (vía `api/`): `sky-payments-upload-requests`
- **Relacionado**: `skyin-gestor-procesos-conciliacion-module` (conciliación), `sky-bank-payroll-generation-bl`

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| Empaquetado | Librería (rollup) |
| Estado | Vuex |
| UI | bootstrap-vue + `vue-file-agent` (upload) |
| Package name | `@skyairline/skyin-payments-upload-module` |

---

## Estructura principal

```
src/
├── payments-upload-module.vue     # UI de carga de archivos
├── api/
│   └── sky-payments-upload-requests.ts
```

---

## Flujo principal

```
1. El portal SKYIN embebe @skyairline/skyin-payments-upload-module
2. El usuario sube el archivo de pagos (vue-file-agent)
3. api/sky-payments-upload-requests → procesa el lote en el wallet
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- Ingreso **batch** de pagos (carga de archivos); alimenta la conciliación.
- Versión temprana (`0.0.8`). Herramienta interna (SKYIN).

# skyin-deudores-upload-module
> Versión: (module) | Última actualización: 07-07-2026

Módulo de **carga de deudores** (SKYIN, backoffice de finanzas). Librería Vue 2
embebible que permite subir el archivo de deudores (clientes con deuda pendiente)
para su procesamiento en el área financiera/crédito. Es parte de la operación de
cobranza/crédito del backoffice.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: el portal SKYIN (finanzas/crédito)
- **Relacionado**: `skyin-credit-line-module`, `skyin-gestor-procesos-conciliacion-module`

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| Empaquetado | Librería (rollup) |
| Estado | Vuex |
| UI | bootstrap-vue |
| Package name | `@skyairline/skyin-deudores-upload-module` |

---

## Estructura principal

```
src/
├── deudores-upload-module.vue     # UI de carga de deudores
├── api/  (requests de carga)
```

---

## Flujo principal

```
1. El portal SKYIN embebe @skyairline/skyin-deudores-upload-module
2. El usuario sube el archivo de deudores
3. api → procesa la carga (finanzas/crédito)
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- Herramienta interna (SKYIN) de **cobranza/crédito**; complementa a `skyin-credit-line-module` y al gestor de conciliación.

# skyin-manifest-extractor-module
> Versión: 1.2.1 | Última actualización: 07-07-2026

Módulo de **extracción de manifiestos** (SKYIN). Librería Vue embebible para
generar/extraer el manifiesto de un vuelo (lista de pasajeros/carga a bordo) desde
el backoffice, típicamente para operaciones, aduana o reporting.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: el portal SKYIN (operaciones)
- **Llamo a** (vía `api/`): `sky-extractor` / `sky-extractor-requests` (servicio de extracción de manifiesto)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| Empaquetado | Librería (rollup) |
| Estado | Vuex |
| UI | bootstrap-vue + `vue-file-agent` |
| Package name | `@skyairline/skyin-manifest` |

---

## Estructura principal

```
src/
├── manifest-module.vue
├── api/
│   ├── sky-extractor.ts · sky-extractor-requests.ts
```

---

## Flujo principal

```
1. El portal SKYIN embebe @skyairline/skyin-manifest
2. El usuario selecciona el vuelo
3. api/sky-extractor → genera/extrae el manifiesto (pasajeros/carga)
4. Descarga/visualiza el resultado
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- Genera **manifiestos de vuelo** (operaciones/aduana). Relacionado con `skycargosupplier-manifest-module` (manifiesto de carga).
- Herramienta interna (SKYIN).

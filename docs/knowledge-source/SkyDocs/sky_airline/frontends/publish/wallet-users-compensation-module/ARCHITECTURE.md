# wallet-users-compensation-module
> Versión: 0.0.11 | Última actualización: 07-07-2026

**Módulo/librería de solicitud de compensación** (`@skyairline/wallet-users-compensation`).
Empaqueta como componente Vue reutilizable el formulario con el que un usuario
solicita una compensación del wallet (ingresa sus datos y recibe la confirmación).
Es el gemelo de `wallet-users-sernac-module`, orientado a compensaciones
(no exclusivamente SERNAC).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: el portal/backoffice de wallet que embebe el módulo
- **Llamo a**: los MS de compensación del wallet (`wallet-compensation-ms` / relacionados)
- **Publicado como**: paquete (build con rollup — `entry.esm.ts`)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| Empaquetado | Librería (rollup — `rollup-plugin-vue`) |
| Estado | Vuex |
| UI | ant-design-vue + `vue-good-table` |
| i18n | vue-i18n |
| HTTP | Axios |
| Package name | `@skyairline/wallet-users-compensation` |

---

## Estructura principal

```
src/
├── entry.esm.ts / entry.ts               # entradas del paquete
├── wallet-users-compensation-module.vue  # módulo principal
├── components/
│   ├── FormCard.vue        # formulario de solicitud
│   ├── RequestButton.vue   # botón de solicitud
│   ├── MessageCard.vue     # mensaje de confirmación/estado
│   └── index.vue
```

---

## Flujo principal

```
1. El portal de wallet importa @skyairline/wallet-users-compensation
2. Renderiza el módulo (FormCard)
3. El usuario ingresa sus datos → RequestButton
4. Llama al MS de compensación (registra la solicitud)
5. MessageCard → muestra el resultado
```

---

## Setup local

```bash
npm install
npm run build      # build de la librería (rollup)
```

---

## Notas especiales

- **Librería embebible** (no MFE single-spa), gemela de `wallet-users-sernac-module` (misma estructura de componentes).
- Versión temprana (`0.0.11`).

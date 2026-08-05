# wallet-users-sernac-module
> Versión: 1.4.5 | Última actualización: 07-07-2026

**Módulo/librería de solicitud de devolución SERNAC** (`@skyairline/wallet-users-sernac`).
Empaqueta como componente Vue reutilizable el formulario con el que un usuario
afectado por una resolución SERNAC solicita su devolución (ingresa sus datos y
recibe la confirmación). Se embebe en el portal/backoffice de wallet; su backend
es `wallet-sernac-ms`.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: el portal/backoffice de wallet que embebe el módulo
- **Llamo a**: `wallet-sernac-ms` (datos y solicitud de devolución SERNAC)
- **Publicado como**: paquete (build con rollup — `entry.esm.ts` / `install` plugin)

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
| Package name | `@skyairline/wallet-users-sernac` |

---

## Estructura principal

```
src/
├── entry.esm.ts / entry.ts        # entradas del paquete (install plugin)
├── lib-components/index           # componentes exportados
├── wallet-users-sernac-module.vue # módulo principal
├── components/
│   ├── FormCard.vue               # formulario de solicitud
│   ├── RequestButton.vue          # botón de solicitud
│   ├── MessageCard.vue            # mensaje de confirmación/estado
│   └── index.vue
```

---

## Flujo principal

```
1. El portal de wallet importa @skyairline/wallet-users-sernac
2. Renderiza wallet-users-sernac-module (FormCard)
3. El usuario ingresa sus datos → RequestButton
4. Llama a wallet-sernac-ms (consulta/solicita la devolución)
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

- **Librería embebible** (no MFE single-spa): se publica como paquete e se importa donde se necesite.
- Backend: `wallet-sernac-ms` (cumplimiento SERNAC/Chile).
- Gemelo de `wallet-users-compensation-module` (misma estructura, para compensaciones).

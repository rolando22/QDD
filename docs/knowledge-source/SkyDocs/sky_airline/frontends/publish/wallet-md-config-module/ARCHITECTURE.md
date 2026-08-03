# wallet-md-config-module
> Versión: 1.0.3 | Última actualización: 07-07-2026

Módulo de **backoffice de configuración del wallet** (MD = Medios de pago /
gestión). Librería Vue 2 embebible con la que los equipos administran los
parámetros de configuración del wallet: listar, crear y editar configuraciones con
modales de confirmación. Es el frontend de administración de la config del wallet.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: el portal de backoffice del wallet que embebe el módulo
- **Llamo a** (vía `api/`): el servicio de configuración del wallet (`wallet-crud-config-il` / `configuration-ms`)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| Empaquetado | Librería (rollup — `rollup-plugin-vue`) |
| Estado | Vuex |
| UI | bootstrap + bootstrap-vue + FontAwesome |
| i18n | vue-i18n |
| HTTP | Axios |
| Package name | `@skyairline/wallet-config-module` |

---

## Estructura principal

```
src/
├── config-module.vue
├── components/
│   ├── config-list.vue              # listado de configuraciones
│   ├── modal-config.vue             # crear/editar configuración
│   ├── modal-confirmation.vue · sky-popup-confirmation.vue
├── api/
│   ├── requests.ts · client.ts
```

---

## Capacidades

| Área | Detalle |
|------|---------|
| Listado | Ver configuraciones (`config-list`) |
| Edición | Crear/editar config (`modal-config`) + confirmación |

---

## Flujo principal

```
1. El portal de wallet embebe @skyairline/wallet-config-module
2. config-list → configuraciones existentes (api/requests)
3. modal-config → crea/edita una configuración
4. modal-confirmation → confirma y persiste (wallet-crud-config-il)
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- Frontend de administración de `wallet-crud-config-il` (config GraphQL del wallet).
- Herramienta interna de backoffice; parte de la familia de módulos de configuración del wallet.

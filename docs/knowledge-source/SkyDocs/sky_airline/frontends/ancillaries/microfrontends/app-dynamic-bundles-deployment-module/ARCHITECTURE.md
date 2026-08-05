# app-dynamic-bundles-deployment-module
> Versión: 0.10.0 | Última actualización: 07-07-2026

Microfrontend de **administración de bundles y productos dinámicos** (ancillaries).
Es la herramienta interna (backoffice) para configurar los paquetes de servicios
(bundles), sus productos y las reglas que determinan qué se ofrece: permite crear,
listar y editar bundles/productos/reglas con filtros y calendarios de vigencia.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me monta**: shell/root-config de backoffice (single-spa)
- **Llamo a**: API de productos/bundles (`/v1/products`, `/v1/products/brand`, `/v1/products/brand/create`, `/v1/get...`) vía axios
- **Downstream**: la configuración editada alimenta el catálogo de bundles que consume el flujo de venta (`is-flight-selector`, ancillaries)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 3 + TypeScript |
| MFE | single-spa-vue |
| Estado | Pinia |
| UI | `@ant-design/icons-vue` |
| Ruteo | vue-router |
| i18n | vue-i18n |
| HTTP | Axios |
| Package name | `@skyin/app-dynamic-bundles-deployment-module` |

---

## Estructura principal

```
src/
├── App.vue
├── views/
│   ├── DynamicBundles.vue · DynamicProducts.vue · ConfigurationBundles.vue
├── components/
│   ├── BundlesTable.vue · BundlesForm.vue
│   ├── ProductsTable.vue · ProductsForm.vue
│   ├── RulesTable.vue · RulesForm.vue
│   ├── TableFilters.vue · CalendarDate.vue · TextFieldCalendar.vue
├── api/
│   ├── products.ts · bundles.ts · getRoutes.ts · axios-instance.ts · index.ts
├── store/ · router/ · utils/ · assets/
```

---

## API consumida

| Endpoint | Uso |
|----------|-----|
| `GET /v1/products` | Listar productos |
| `GET /v1/products/brand` | Productos por brand |
| `POST /v1/products/brand/create` | Crear producto/brand |
| `GET /v1/get...` (getRoutes) | Rutas/datos auxiliares |

---

## Flujo principal

```
1. El shell de backoffice monta el MFE (single-spa)
2. Vista DynamicBundles / DynamicProducts / ConfigurationBundles
3. api/products.ts + bundles.ts → carga catálogo actual
4. Admin crea/edita bundle, producto o regla (Forms + calendarios de vigencia)
5. POST a la API → persiste la configuración
6. El catálogo actualizado se usa en el flujo de venta
```

---

## Setup local

```bash
npm install
npm run serve
```

---

## Notas especiales

- Es una herramienta **de administración interna** (no cara al cliente): configura el catálogo que después consumen los MFEs de venta.
- Versión temprana (`0.10.0`).

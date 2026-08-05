# skyin-financial-module
> Versión: (module) | Última actualización: 07-07-2026

Módulo de **backoffice financiero/facturación** (SKYIN). Librería Vue embebible con
la que finanzas gestiona la facturación: productos de billing, reportes de control,
edición y consulta con filtros por rango de fechas. Es uno de los módulos más
grandes de la suite (51 componentes). Ver [flujo-backoffice-skyin.md](../../../flujos/flujo-backoffice-skyin.md).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: el portal SKYIN (finanzas)
- **Llamo a** (vía `api/`): billing-products, billingControl / billingControlComp, authCloud (autorización)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2 |
| Empaquetado | Librería (rollup) |
| Estado | Vuex |
| UI | bootstrap-vue + vue-good-table |
| Package name | `@skyairline/skyin-financial` |

---

## Estructura principal

```
src/
├── FinancialModule.vue           # módulo raíz
├── components/
│   ├── Table.vue · TableApi.vue · ControlReport.vue
│   ├── EditForm.vue · DateRangeFilter.vue
├── api/
│   ├── billing-products.ts · billingControl.ts · billingControlComp.ts
│   ├── authCloud.ts · authCloudControl.ts
```

---

## Capacidades

| Área | Detalle |
|------|---------|
| Facturación | Productos de billing y su control (`billingControl`) |
| Reportes | Control report con filtro por rango de fechas |
| Edición | `EditForm` sobre los registros de billing |

---

## Flujo principal

```
1. El portal SKYIN embebe @skyairline/skyin-financial
2. DateRangeFilter → filtra por período
3. api/billing-products + billingControl → carga facturación
4. ControlReport / EditForm → consulta y edita
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- Módulo grande (51 componentes) del área de finanzas/facturación.
- Herramienta interna (SKYIN); no cara al cliente.

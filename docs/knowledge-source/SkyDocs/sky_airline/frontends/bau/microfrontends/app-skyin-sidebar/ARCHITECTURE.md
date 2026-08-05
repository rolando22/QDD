# app-skyin-sidebar
> Versión: 1.3.0 | Última actualización: 14-07-2026

Microfrontend de la **barra lateral de navegación del backoffice interno SkyIn**. Renderiza el menú lateral que permite moverse entre los módulos de SkyIn (order, refunds, routers, notifications, payout, etc.). Es un componente `single-spa` presentacional/de navegación, persistente en el shell de SkyIn.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell del backoffice **SkyIn** (single-spa), como layout persistente.
- **Navegación**: enruta hacia los MFEs `app-skyin-*` (order, refunds, routers, notifications, payout).
- **HTTP**: ninguno — presentacional (sólo `SideBar.vue` + util de iconos).

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue + TypeScript |
| MFE | **single-spa** (`@skyin/app-skyin-sidebar`) |
| Contenido | navegación (sin backend) |

---

## Estructura principal

```
src/
├── main.ts          # single-spa lifecycles
├── SideBar.vue      # menú lateral
└── utils/getIcon.ts # resolución de iconos del menú
```

---

## Notas especiales

- **Layout/navegación puro**: define la estructura de navegación de SkyIn; no consume servicios. Cambios de menú se hacen en `SideBar.vue`.
- **Scope `@skyin`** (backoffice interno). Persistente en el shell junto al resto de `app-skyin-*`.

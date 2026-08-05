# dashboard-ancillaries
> Versión: 1.0.x (`@skyairline/dashboard-ancillaries-mfe`) | Última actualización: 14-07-2026

Microfrontend **dashboard de ancillaries** de Sky. Panel para visualizar información/gestión de los servicios adicionales. Es un MFE `single-spa`; en el estado actual del repo es **temprano/scaffold** (contiene `DashboardAncillaries.vue` junto con un `HelloWorld.vue` de plantilla y soporta modo `standalone`), sin una integración de datos consolidada.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell del dominio ancillaries (single-spa).
- **HTTP**: sin cliente consolidado en el código actual (repo en etapa temprana).

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue |
| MFE | **single-spa** (`@skyairline/dashboard-ancillaries-mfe`, modo standalone) |
| Build | vue-cli-service |

---

## Estructura principal

```
src/
├── main.js                    # single-spa lifecycles
├── DashboardAncillaries.vue   # panel
└── components/HelloWorld.vue  # scaffold (plantilla)
```

---

## Notas especiales

- **Etapa temprana / WIP**: conserva `HelloWorld.vue` de la plantilla `arquitecturabase-application`; el dashboard aún no tiene integración de datos consolidada. Verificar si está en desarrollo o abandonado.
- Dominio ancillaries.

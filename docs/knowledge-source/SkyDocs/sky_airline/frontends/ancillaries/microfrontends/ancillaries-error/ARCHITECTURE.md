# ancillaries-error
> Versión: 1.0.x | Última actualización: 14-07-2026

Microfrontend de la **pantalla de error del flujo de compra de servicios adicionales (ancillaries)**. Se muestra cuando la compra de ancillaries falla, informando al usuario y ofreciendo salidas de recuperación. Es el par de `ancillaries-successful` (éxito vs error) del mismo flujo. Es un MFE `single-spa` presentacional.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell del flujo de compra de ancillaries (single-spa), en la rama de error.
- **HTTP**: mínimo/ninguno — es presentacional (`AncillariesError.vue`).

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue |
| MFE | **single-spa** (`@skyairline/ancillaries-error`) |
| Build | vue-cli-service (`local`/`qa`) |

---

## Estructura principal

```
src/
├── main.js                # single-spa lifecycles
└── AncillariesError.vue   # pantalla de error
```

---

## Notas especiales

- **Par de `ancillaries-successful`**: éxito vs. error del mismo flujo de compra de servicios.
- Presentacional; la lógica de compra vive aguas arriba (`add-services-*`, pricing).

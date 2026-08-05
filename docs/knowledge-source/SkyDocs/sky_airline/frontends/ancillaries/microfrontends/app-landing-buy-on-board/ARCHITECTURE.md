# app-landing-buy-on-board
> Versión: 1.0.x | Última actualización: 14-07-2026

Microfrontend **landing (informativo) de Buy on Board (venta a bordo)** de Sky. Página presentacional que promociona y explica el catálogo de productos disponibles a bordo mediante bloques de contenido (`ContentSection`). No consume backend: es contenido estático montado por el shell como `single-spa`.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell del sitio (single-spa).
- **HTTP**: ninguno — MFE presentacional (`App.vue` + `ContentSection.vue`).

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue + TypeScript |
| MFE | **single-spa** (`@skyairline/app-landing-buy-on-board`) |
| Contenido | estático (sin backend) |

---

## Notas especiales

- **Presentacional**: promociona la venta a bordo (comida/bebida/productos); es informativo, no un carrito. Familia `app-landing-*` (bloques `Content*`).

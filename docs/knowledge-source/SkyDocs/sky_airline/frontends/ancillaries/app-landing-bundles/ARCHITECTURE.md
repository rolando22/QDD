# app-landing-bundles
> Versión: 1.0.x | Última actualización: 14-07-2026

Microfrontend **landing (informativo) de los bundles (combos de servicios/ancillaries)** de Sky. Página presentacional que promociona y explica los paquetes de servicios mediante bloques de contenido (`ContentSection`). No consume backend: es contenido estático montado por el shell como `single-spa` (la compra real de bundles vive en los shops/MS de ancillaries).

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
| MFE | **single-spa** (`@skyairline/app-landing-bundles`) |
| Contenido | estático (sin backend) |

---

## Notas especiales

- **Presentacional**: informa sobre bundles; la confirmación de fares de bundles la hacen `bo-sky-dpgateway`/pricing. Familia `app-landing-*` (bloques `Content*`).

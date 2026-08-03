# cda-home
> Versión: 2.1.5 | Última actualización: 14-07-2026

Microfrontend **home del Centro de Ayuda (CDA)** de Sky. Es el help center de autoservicio del cliente: portada, **categorías** de ayuda, **búsqueda** de artículos, vista de **respuesta/artículo** y **FAQ**. El contenido y el buscador se apoyan en **Inbenta** (Knowledge Management SDK). Se monta como `single-spa` en el shell `cda` y enlaza al sitio MMB.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell `cda` (single-spa / import-map `importmap-cda`).
- **Contenido/búsqueda**: **Inbenta KM** (`src/assets/inbenta/inbenta-km-sdk.js`) — base de conocimiento y buscador semántico.
- **Enlaza a**: sitio MMB (`VUE_APP_MMB_SITE`) para gestiones que requieren la reserva.

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue |
| MFE | **single-spa** (`@skyairline/cda-home`, import-map `importmap-cda`) |
| Contenido/Buscador | **Inbenta** Knowledge Management SDK |
| Router | vue-router (`src/router/router.js`) |
| Build | vue-cli-service |

---

## Estructura principal

```
src/
├── views/helpCenter/
│   ├── helpCenterView.vue     # portada del centro de ayuda
│   ├── HelpCategoryView.vue   # categorías
│   ├── SearchResultView.vue   # resultados de búsqueda (Inbenta)
│   ├── HelpAnswerView.vue     # detalle de artículo/respuesta
│   ├── HelpFaq.vue            # FAQ
│   └── components/ContentRelated.vue
├── services/                  # helpCenterUtils, dom
├── assets/inbenta/inbenta-km-sdk.js
└── router/router.js · store_modules/
```

---

## Flujo principal

```
1. El shell cda monta el MFE
2. Inbenta KM carga categorías/artículos
3. Usuario busca → SearchResultView (Inbenta) → HelpAnswerView
4. Si necesita gestionar su reserva → enlace a MMB (VUE_APP_MMB_SITE)
```

---

## Notas especiales

- **Depende de Inbenta**: el contenido y el buscador no son propios; vienen del SDK KM de Inbenta. Cambios de contenido se hacen en Inbenta, no en el repo.
- **Home del help center**: es la portada/navegación; otras piezas de servicios (contacto, MMB) complementan la atención.

# app-public-market-home
> Versión: 1.0.8 | Última actualización: 14-07-2026

Microfrontend de la **home del portal de Mercado Público** (compras del Estado) de Sky. Es la página de inicio del canal tras el acceso: presenta la entidad/mercado y da el punto de partida para iniciar la búsqueda/venta. Consume los datos de la empresa/entidad y enlaza con el flujo de venta inicial. Es un MFE `single-spa` de la familia mercado público.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell del portal de mercado público (single-spa).
- **Yo llamo (HTTP)** — vía APIM (subscription key):
  - `business-client` (`VUE_APP_BUSINESS_BUSINESS_BASEURL`) — datos de la entidad/empresa
  - `initial-sales` (`VUE_APP_INITIAL_SALES_BASE_URI`) — inicio de la venta
- **Config**: `constants/home-markets.js` (mercados soportados).

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue |
| MFE | **single-spa** (`@skyairline/app-public-market-home`) |
| HTTP | Axios (`api/business-client`) vía APIM |

---

## Estructura principal

```
src/
├── PublicMarketHome.vue     # home del portal
├── api/business-client/     # datos de entidad
├── constants/home-markets.js
└── main.js
```

---

## Flujo principal

```
1. Tras el acceso (app-public-market-declaration), el shell monta la home
2. Carga datos de la entidad (business-client)
3. El usuario inicia la búsqueda/venta (initial-sales)
```

---

## Notas especiales

- **Home post-login del canal estatal**: punto de entrada; el ABM/reportes viven en `portal-backoffice-perucompras` y las BL corporativas.
- Familia mercado público (`home`, `header`, `declaration`).

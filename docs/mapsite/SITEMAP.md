# Site map de los portales de Sky

> Índice de las **páginas públicas y privadas de Sky**, separadas por portal.
> Cada portal es un **root-config de single-spa** independiente: un repo propio con su
> `microfrontend-layout.html` (o `web-apps-layout.html`) que declara qué microfrontend (MFE)
> se monta en cada ruta.
>
> Fuente: layouts reales en `<root>/src/` dentro del workspace de repos de Sky.
> Última extracción: 06-08-2026.

---

## Cómo leer estos documentos

- **Ruta** — el path tal cual lo declara el layout single-spa. Casi todos los portales cuelgan
  de un prefijo `/:language/:homeMarket` (ej. `/es/chile`, `/es/peru`).
- **MFE** — el nombre del paquete registrado en single-spa (`@skyairline/...`, `@sky/...`, `@skyin/...`).
- **Repo** — la carpeta del workspace de Sky cuyo `package.json` declara ese nombre.
  `—` significa que el MFE no está clonado localmente.
- El paquete se resuelve en runtime por **importmap** (`src/index.ejs`), con una URL por variable
  de entorno del despliegue. Un mismo nombre de paquete puede resolver a builds distintos según
  el portal (ver nota en [Mercado Público](sitemap/mercado-publico.md)).

---

## Portales

| # | Portal | Root-config (repo) | Qué es | Detalle |
|---|--------|--------------------|--------|---------|
| 1 | **Retail / Sitio público** | `retail` | Home de skyairline.com + ~30 landings de contenido | [retail.md](sitemap/retail.md) |
| 2 | **Initial Sale** | `initial-sale` | Flujo de compra B2C: búsqueda → asientos → pasajeros → ancillaries → pago → confirmación | [initial-sale.md](sitemap/initial-sale.md) |
| 3 | **MMB (Manage My Booking)** | `mmb` | Gestión post-venta: cambio, devolución, endoso, asientos, ancillaries, reclamos | [mmb.md](sitemap/mmb.md) |
| 4 | **Corporativo / B2B** | `root-business` | Portal de empresas: login, home, gestión, viajes, pasajeros frecuentes, checkout | [corporativo.md](sitemap/corporativo.md) |
| 5 | **Mercado Público** | `root-public-market` + `root-public-market-initial-sale` | Canal estatal (licitaciones): portal de gestión + su propio flujo de venta | [mercado-publico.md](sitemap/mercado-publico.md) |
| 6 | **Payment Link** | `payment-link` | Landing de pago por link: reserva, confirmación, kiosco, variante corporativa | [payment-link.md](sitemap/payment-link.md) |
| 7 | **CDA (Centro de Ayuda)** | `cda` | Centro de ayuda al pasajero + perfil/wallet | [cda-support.md](sitemap/cda-support.md) |
| 8 | **Support (CDA interno)** | `support` | Shell mínimo del home de soporte interno | [cda-support.md](sitemap/cda-support.md) |
| 9 | **SKYIN (backoffice)** | `root-skyin` | Backoffice interno: finanzas, manifiestos, órdenes, afectaciones, wallet, etc. | [skyin.md](sitemap/skyin.md) |
| 10 | **Availability (embebido)** | `availability` | Shell para embeber asientos y ancillaries fuera de un flujo completo | [embebidos.md](sitemap/embebidos.md) |
| 11 | **Chat** | `chat` | Shell que solo monta el SDK de chatbot sobre el prefijo de idioma/mercado | [embebidos.md](sitemap/embebidos.md) |

**Capa de backend:** [backends.md](sitemap/backends.md) — qué microservicios llama cada ruta,
con los flujos reconocidos (login retail vs. corporativo, apertura del registro de venta,
pago por wallet, devolución, declaración jurada estatal).

Otros roots existentes que **no son portales de negocio**:

- `arquitecturabase-root-config` — plantilla base (quickstart) para nuevos root-config.
- `root-business-feature-flags` — librería de feature flags del canal corporativo, sin rutas.

---

## MFEs compartidos entre portales

Estos se montan en varios portales, casi siempre fuera de cualquier `<route>` (siempre activos):

| MFE | Repo | Presente en |
|-----|------|-------------|
| `@sky/app-retail-header` | `app-retail-header` | Retail, Initial Sale, MMB, CDA, Payment Link, Mercado Público IS |
| `@sky/app-retail-footer` | — | Retail, Initial Sale, MMB, Corporativo, CDA, Payment Link, Mercado Público IS |
| `@skyairline/app-sky-login` | `app-sky-login` | Retail, Initial Sale, MMB, CDA, Mercado Público IS |
| `@skyairline/app-business-header` | `app-business-header` | Initial Sale, MMB, Corporativo, Payment Link |
| `@skyairline/app-shopping-cart` | `app-shopping-cart` | Initial Sale, MMB, Mercado Público IS |
| `@skyairline/util-chatbot-sdk` | `util-chatbot-sdk` | Retail, MMB, CDA, Chat |
| `@skyairline/app-retail-sidebar` | — | Retail, Initial Sale, MMB, CDA, Payment Link, Mercado Público IS (bloque `/profile`) |
| `@skyairline/app-retail-payment-process` | `app-retail-payment-process` | Initial Sale, MMB, Corporativo, Payment Link, Mercado Público IS |
| `@skyairline/purchase-confirmation-mfe` | `app-reservation-order` | Initial Sale, Corporativo, Mercado Público (ambos roots) |
| `@skyairline/app-page-error` | `error-page-hive` | Initial Sale, Corporativo, Mercado Público IS, Retail |

### El bloque `/profile` es un patrón repetido

Retail, Initial Sale, MMB, CDA, Payment Link y Mercado Público IS montan **el mismo sub-árbol**:

```
/:language/:homeMarket/profile          → app-retail-sidebar (columna izquierda)
├── /sky-my-profile                     → app-retail-account-profile
└── /wallet                             → app-retail-wallet
```

Variaciones: Initial Sale agrega `/profile/points-purchase` (+ `/payment-process` anidado);
MMB expone el wallet como `/profile/wallet` y además solo `sky-my-profile` bajo `/profile`;
CDA usa `@skyairline/sky-wallet-mfe` en vez de `app-retail-wallet`.

Se repite porque viene de la plantilla `arquitecturabase-root-config`, que ya trae ese bloque
junto con el redirect a `/es/chile`, el prefijo `/:language/:homeMarket`, header, footer,
login y `/register`. Todo portal nuevo arranca con ese esqueleto.

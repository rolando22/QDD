# Retail — sitio público (home + landings)

- **Root-config**: `retail`
- **Layout**: `retail/src/microfrontend-layout.html`
- **Prefijo**: `/:language/:homeMarket` (sin redirect declarado en el layout)
- **Particularidad**: es el único root con `server.mjs` y `404.html` propios

Es la cara pública de skyairline.com: la home comercial y todas las landings de contenido.
No contiene el flujo de compra — el buscador (`flight-box`) está montado acá, pero al buscar
se salta al root de [Initial Sale](initial-sale.md).

---

## Árbol

```
/:language/:homeMarket
│
├── [siempre activos]
│   ├── @sky/app-retail-header (sticky) ................ app-retail-header
│   ├── @skyairline/util-chatbot-sdk ................... util-chatbot-sdk
│   ├── @skyairline/flight-box (buscador, sobre toda ruta)  flight-box
│   ├── @skyairline/app-sky-login ..................... app-sky-login
│   └── @sky/app-retail-footer ........................ —
│
├── (default) ── HOME
│   └── @sky/app-retail-home .......................... app-retail-home
│
├── PRODUCTO Y TARIFAS
│   ├── /tarifas-y-servicios ....... app-landing-bundles ......... app-landing-bundles
│   ├── /tarifario-de-productos .... app-landing-services-shop .... —
│   ├── /equipaje .................. app-landing-ancillaries ...... app-landing-ancillaries
│   ├── /vuela-flexible ............ app-sky-flexibles-flights .... —
│   └── /travel-sky ................ app-landing-travel-sky ....... —
│
├── FIDELIZACIÓN Y BILLETERA
│   ├── /skyplus ................... app-landing-skyplus .......... —
│   ├── /billetera ................. app-landing-wallet ........... app-landing-wallet
│   ├── /usar-voucher .............. app-landing-voucher .......... app-landing-voucher
│   └── /skyers .................... app-landing-skyers ........... —
│
├── APP MÓVIL
│   ├── /app ....................... app-landing-sky-app .......... app-landing-sky-app
│   ├── /tyc-app ................... app-landing-terms-and-conditions-app  app-landing-terms-and-conditions-app
│   └── /tyc-skyplus-billetera-app . app-landing-tyc-skyplus-billetera-app  app-landing-tyc-skyplus-billetera-app
│
├── POST-VENTA Y DEVOLUCIONES
│   ├── /devoluciones .............. app-landing-refunds .......... app-landing-refunds
│   ├── /devoluciones-tasas-de-embarque  app-devoluciones-tasas-de-embarque  app-devoluciones-tasas-de-embarque
│   └── /standby ................... app-landing-standby-mmb ...... app-landing-standby-mmb
│
├── VIAJE E INFORMACIÓN AL PASAJERO
│   ├── /restricciones-de-viaje .... app-sky-requirements ......... app-sky-requirements
│   ├── /recomendaciones-de-viaje .. app-landing-recomendations ... —
│   ├── /timatic-regulations ....... timatic-regulations .......... —
│   ├── /experiencia-a-bordo ....... app-experiencia-a-bordo ...... —
│   ├── /experiencia-digital ....... app-experiencia-digital ...... —
│   ├── /kiosko .................... app-landing-cuss ............. —
│   ├── /nuevo-aeropuerto-lima ..... app-landing-new-lim-airport .. —
│   └── /contingency-meals ......... app-landing-contingency-meals  —
│
├── INSTITUCIONAL Y LEGAL
│   ├── /quienes-somos ............. app-quienes-somos ............ —
│   ├── /canales-de-atencion ....... app-canales-de-atencion ...... —
│   ├── /terminos-y-condiciones .... app-landing-terms-and-conditions  —
│   ├── /accesibilidad-web ......... app-accesibilidad-web ........ —
│   ├── /customer-service-plan ..... app-customer-service-plan .... —
│   └── /tarmac-delay-contigency-plan  app-tarmac-delay-contigency-plan  —
│
├── CUENTA
│   ├── /register .................. @skyairline/app-accounts ..... —
│   ├── /login ..................... @skyairline/app-accounts ..... —
│   └── /profile ─── sidebar + contenido
│         ├── [sidebar] @skyairline/app-retail-sidebar ........... —
│         ├── /sky-my-profile → app-retail-account-profile ....... app-retail-account-profile
│         └── /wallet         → app-retail-wallet ................ app-retail-wallet
│
└── /page-error ... @skyairline/app-page-error ................... error-page-hive
```

Todos los MFEs de landing están bajo el prefijo `@skyairline/` salvo `@sky/app-retail-home`
y `@sky/app-retail-header|footer`.

---

## Notas

- **31 landings** declaradas en el layout. Las rutas están en español (`/equipaje`,
  `/quienes-somos`) aunque el prefijo `:language` acepta otros idiomas: el segmento de idioma
  cambia el contenido, no el slug.
- **`flight-box` se monta fuera de toda ruta**: el buscador de vuelos aparece en la home y en
  cualquier landing.
- El bloque `/profile` es el mismo patrón compartido con Initial Sale, MMB y CDA.
- Muchas landings **no están clonadas localmente** (`—`): sus repos existen en GitLab pero no en
  `/Users/adrian/qurable/sky`.
- El contenido de varias landings viene de ButterCMS (`util-butter-cms`, repo compartido).

## Landings que existen como repo pero no tienen ruta en este layout

`app-landing-buy-on-board`, `app-landing-charter` (canal corporativo),
`app-landing-bundles` también se usa desde otros contextos, `app-landing-terms-and-conditions-app`.
Se sirven embebidas o desde otro root.

# app-retail-home

> Version: 2.0.0 | Last updated: 18-07-2026
- Repo local analizado: `<workspace>/app-retail-home` (código leído desde `origin/main` en `3b9b25e`)
- Remote GitLab: `sky_airline/frontends/ventas/microfrontends/app-retail-home`
- Estado de actualizacion: `git fetch origin main` exitoso; no se hizo pull ni se modificó el checkout, que permanece en `hotfix/vc-1585`.

## Resumen

`app-retail-home` es la home pública de ventas: muestra la propuesta editorial y las alternativas de viaje del mercado seleccionado, guía el cambio de país cuando corresponde y ofrece retomar una reserva pendiente de pago. También adapta el hero a la modalidad de búsqueda y publica la señal de que la home ya quedó visible.

No expone APIs propias ni persistencia local de dominio. Su comportamiento depende de los utilities compartidos importados por import map y de props entregadas por el root-config.

---

## Document traceability

- **Generated with**: `sky-map-subsystem`
- **Skill version**: `2.2.0`
- **LLM**: `GPT-5`

## Evidence basis

- **Direct source**: `src/main.js:singleSpaVue` — lifecycles single-spa y props `getIpStackInfo` / `COUNTRY_HM_URL`.
- **Direct source**: `src/stores/index.js:initStore` — usa `window.__SKY_HOME_CMS__` cuando está disponible; si no, invoca `getPage({ name: 'home' })`.
- **Direct source**: `src/RetailHome.vue:onMounted`, `src/components/RHBannerHeader.vue:onMounted` — publica `sky:home-ready` y `bannerHasLoaded`; el banner consume el evento de fondo dinámico.
- **Direct source**: `src/components/RHVitrina.vue` y `src/utils/RHCarousel.vue` — vitrina de destinos desktop/mobile basada en datos de ButterCMS.
- **QA runtime/config**: no se encontró YAML de `app-retail-home` o `retail-home` en `configuration-qa-k8s`; no se infieren destinos desde configuración.

## Position in the system

- **Called by**: shell single-spa mediante los lifecycles exportados; el checkout prueba las props consumidas, pero no se confirmó en esta corrida el código del root-config que lo monta.
- **I call**: `@sky/util-butter-cms` para cargar la página `home` cuando el shell no la precargó; `@skyairline/util-registry-manager` para consultar el pago pendiente.
- **Browser contracts**: recibe `SEARCH_BOX_DYNAMIC_BACKGROUND_CHANGED` (emisor no confirmado) y publica `bannerHasLoaded` y `sky:home-ready`.


---

## Tecnologia

| Area | Detalle |
| --- | --- |
| Framework | Vue 3 con Composition API |
| Orquestacion | single-spa-vue, `libraryTarget: system` |
| Estado | Pinia (`useStore`) |
| Carrusel | Swiper 14 para la vitrina mobile |
| UI | `@skyairline/designsystem`, `ant-design-vue`, `@ant-design/icons-vue` |
| CMS | `@sky/util-butter-cms` (`getPage({ name: "home" })`) |
| Feature flags | `@skyairline/util-sale-core` (`featureFlagsService`) |
| Registro/pago pendiente | `@skyairline/util-registry-manager` (`getPaymentPending`) |
| Tests locales | No se encontraron specs/tests en el checkout analizado |

## Montaje Single-Spa

`src/main.js` crea la aplicacion Vue para single-spa y monta `RetailHomePrincipal`.

Durante `handleInstance`:

- registra Ant Design Vue y Pinia;
- inyecta `getIpStackInfo` desde props del root para resolver geolocalizacion;
- inyecta `COUNTRY_HM_URL` desde props del root para saber que URL corresponde a cada home-market.

`vue.config.js` deja como externos:

- `vue`
- `@skyairline/designsystem`
- `@sky/util-butter-cms`
- `@skyairline/utils-marking-google-analytics`
- `@skyairline/util-login-store`
- `@skyairline/util-registry-manager`
- `@skyairline/util-sale-core`

El `package.json` declara los import maps `importmap-retail` e `importmap-root-public-market-initial-sale`.

## Flujo Principal

1. single-spa monta `RetailHomePrincipal`.
2. `RetailHomePrincipal` registra el listener de resize y llama `store.initStore()`.
3. `initStore()` intenta obtener geolocalizacion ejecutando la prop inyectada `getIpStackInfo()`.
4. `initStore()` usa `window.__SKY_HOME_CMS__` si el shell/edge lo precargó; en caso contrario llama `getPage({ name: "home" })` desde `@sky/util-butter-cms`.
5. Con la respuesta del CMS, `RetailHomePrincipal` ajusta `document.title` y `meta[name="description"]` usando `quick_accesses.titleseo` y `quick_accesses.metadescription`.
6. `RetailHomePrincipal` consulta el flag `enabled_pending_payment_home` con `featureFlagsService.getFeatureFlag(..., true)`.
7. Si el flag esta activo, ejecuta `store.checkPendingPaymentRegistry()`.
8. `checkPendingPaymentRegistry()` llama `getPaymentPending()` y solo muestra alerta si el status recibido es `PAYMENT_PENDING`.
9. `RetailHome` renderiza componentes dinamicamente segun las secciones activas de `cms.fields`.
10. Si `search_box` esta activo, inserta `tactical_banner` inmediatamente despues para evitar duplicarlo en su posicion original del CMS; también incluye `vitrina` si ButterCMS la activa.
11. Al montar, `RetailHome` publica `sky:home-ready`; `RHBannerHeader` cambia sus fondos si recibe el contrato v2 del buscador.

## Secciones Renderizadas Desde CMS

| Key CMS | Componente | Comportamiento |
| --- | --- | --- |
| `search_box` | `RHBannerHeader` | Renderiza imagen principal y emite `bannerHasLoaded` en `window`. |
| `tactical_banner` | `RHTacticalBanner` | Banner promocional post-search-box con imagen, CTA y URL definida por ButterCMS. |
| `quick_accesses` | `RHQuickSection` | Accesos rapidos, H1 SEO invisible y apertura de links en nueva pestana. |
| `huincha` | `RHcarouselHeader` | Carrusel de alertas con avance cada 5 segundos. |
| `caluga` | `RHCaluga` | Cards de destinos/ofertas, promocion destacada y descuentos. |
| `benefits` | `RHBenefit` | Cards editoriales con CTA desde CMS. |
| `experience` | `RHExperiencSection` | Slider de notificaciones/experiencias con links externos. |
| `value_proposition` | `RHValueProposal` | Bloque editorial con imagen de fondo y CTA opcional. |
| `travel_america` | `RHTravelAmerica` | Carousel de destinos por pais; usa datos CMS o fallback local. |
| `chile_destinations` | `RHChileDestinations` | Grilla de destinos por filas; usa datos CMS o fallback local. |
| `geo_location_modal` | Modal en `RetailHome` | Copys y labels del modal de cambio de home-market. |
| `vitrina` | `RHVitrina` | Muestra cards de destinos del CMS: layout modular en desktop y carrusel en mobile. |

## Integraciones Entrantes

| Origen | Evidencia | Que entrega |
| --- | --- | --- |
| Shell single-spa | Props leídas en `src/main.js` | `getIpStackInfo` y `COUNTRY_HM_URL`; el productor no se confirmó en esta corrida. |
| Shell/edge (no confirmado) | `window.__SKY_HOME_CMS__` leído en `src/stores/index.js` | Contenido de `home` precargado, con lo que se evita la llamada a ButterCMS. |
| Browser/window | `window.location`, `sessionStorage["geo-localization-client"]` | Pais/idioma/home-market actual y decision de redireccion. |
| ButterCMS | `getPage({ name: "home" })` | Secciones activas, textos SEO, imagenes, URLs y CTAs. |

No se encontró YAML de QA que nombre explícitamente a este MFE. El `package.json` declara `importmap-retail` e `importmap-root-public-market-initial-sale`, pero eso no prueba por sí solo qué root-config lo monta.

## Integraciones Salientes

| Destino | Metodo | Cuando se usa |
| --- | --- | --- |
| `@sky/util-butter-cms` | `getPage({ name: "home" })` | Carga inicial de contenido editorial de home. |
| `window.__SKY_HOME_CMS__` | Lectura de variable global | Reutiliza contenido de home precargado por un productor no confirmado y omite la llamada CMS. |
| `@skyairline/util-sale-core` | `featureFlagsService.getFeatureFlag("enabled_pending_payment_home", true)` | Habilita o deshabilita la alerta de reserva con pago pendiente. |
| `@skyairline/util-registry-manager` | `getPaymentPending()` | Obtiene una reserva pendiente de pago para mostrar CTA a checkout link. |
| URLs CMS | `window.open(url, "_blank")` o `window.location.href` | Navegacion de cards, quick accesses, banners y CTA tactico. |
| Browser event bus | `window.dispatchEvent(new CustomEvent("bannerHasLoaded"))` | Avisa a otros MFEs/shell que el banner principal ya cargo. |

## Geolocalizacion Y Home-Market

`RetailHome` calcula idioma y pais desde `window.location`. Si la URL contiene `uruguay`, redirige automaticamente a `/<language>/otros`.

Para otros paises:

- compara el pais detectado por `getIpStackInfo()` contra `COUNTRY_HM_URL`;
- si el pais tiene URL configurada y no coincide con el home-market actual, muestra modal;
- si el pais no esta soportado y no existe `geo-localization-client` en sessionStorage, redirige a `/<language>/otros`;
- el boton de confirmacion redirige a `/<language>/<COUNTRY_HM_URL[country].url>` o `/<language>/otros`.

## Pago Pendiente

La alerta `RHPendingPaymentAlert` solo aparece cuando:

- el flag `enabled_pending_payment_home` esta activo;
- `getPaymentPending()` responde un objeto con `status === "PAYMENT_PENDING"`;
- el store pudo construir `firstName`, `lastName`, `expirationDate`, `expirationTime` y `checkoutLink`.

El componente muestra una alerta fija en la home y el CTA `Finalizar el pago` apunta al `checkoutLink` recibido. La expiracion se formatea con `Intl.DateTimeFormat("es-CL")` y usa la timezone del browser con fallback `America/Santiago`.

## Eventos Browser

| Evento | Publisher | Payload | Uso esperado |
| --- | --- | --- | --- |
| `bannerHasLoaded` | `RHBannerHeader` | `{}` | Permitir que el shell u otros MFEs reaccionen cuando el hero/banner esta montado. |
| `sky:home-ready` | `RetailHome` | `{}` | Indica, tras dos `requestAnimationFrame`, que la primera pintura de la home terminó; el consumidor no se confirmó en código fuente local. |
| `SEARCH_BOX_DYNAMIC_BACKGROUND_CHANGED` | No confirmado | Debe incluir `boxVersion: 'v2'` y `product: 'flights' | 'packages'` | `RHBannerHeader` ajusta el fondo del hero; ignora otros valores. |

## Main flow

```mermaid
sequenceDiagram
    participant Shell as Shell o edge no confirmado
    participant Home as app-retail-home
    participant CMS as ButterCMS utility
    participant Registry as util-registry-manager

    Shell->>Home: mount single-spa + props
    alt window.__SKY_HOME_CMS__ disponible
        Shell->>Home: contenido CMS precargado
    else sin precarga
        Home->>CMS: getPage({ name: home })
        CMS-->>Home: secciones editoriales
    end
    Home->>Registry: getPaymentPending() si el flag está activo
    Registry-->>Home: estado y checkoutLink
    Home-->>Shell: sky:home-ready
```

## Notas De Calidad

- `RHTravelAmerica` y `RHChileDestinations` incluyen datos dummy con imagenes externas de Unsplash como fallback cuando ButterCMS no entrega datos.
- `RetailHome` asume que `COUNTRY_HM_URL` existe al evaluar `COUNTRY_HM_URL[country]`; si el root no entrega esa prop, el default `false` podria provocar error en runtime.
- El proveedor de `window.__SKY_HOME_CMS__`, el emisor de `SEARCH_BOX_DYNAMIC_BACKGROUND_CHANGED` y el consumidor de `sky:home-ready` no se confirmaron porque no hubo coincidencia fuente local en los root-configs disponibles.

## Detected problems

| Priority | Problem | Location | Suggestion |
| --- | --- | --- | --- |
| Medium | No hay specs para CMS precargado/fallback, vitrina, geolocalización, flag ni pago pendiente. | Árbol `origin/main` sin archivos de test | Agregar pruebas de store y de los contratos browser. |
| Medium | `COUNTRY_HM_URL` puede ser `false` por defecto y luego se accede como mapa. | `src/RetailHome.vue` | Validar el valor antes de `COUNTRY_HM_URL[country]` y degradar sin redirección. |

## Dependencias Humanamente Relevantes

| Dependencia | Rol |
| --- | --- |
| `@sky/util-butter-cms` | Fuente de verdad de contenido de home. |
| `@skyairline/util-registry-manager` | Consulta reserva con pago pendiente. |
| `@skyairline/util-sale-core` | Feature flag de alerta de pago pendiente. |
| `@skyairline/designsystem` | Componentes de UI compartidos. |
| `@skyairline/utils-marking-google-analytics` | Externo declarado, sin uso directo encontrado en `src`. |
| `@skyairline/util-login-store` | Externo declarado, sin uso directo encontrado en `src`. |

## Evidencia Revisada

- `README.md`
- `package.json`
- `vue.config.js`
- `.env.standalone`
- `src/main.js`
- `src/stores/index.js`
- `src/RetailHomePrincipal.vue`
- `src/RetailHome.vue`
- `src/components/RHBannerHeader.vue`
- `src/components/RHVitrina.vue`
- `src/components/RHTacticalBanner.vue`
- `src/components/RHPendingPaymentAlert.vue`
- `src/components/RHQuickSection.vue`
- `src/components/RHCaluga.vue`
- `src/components/RHBenefit.vue`
- `src/components/RHExperiencSection.vue`
- `src/components/RHValueProposal.vue`
- `src/components/RHTravelAmerica.vue`
- `src/components/RHChileDestinations.vue`
- `src/components/RHcarouselHeader.vue`
- `src/utils/eventsModules/searchDispatchEvents.js`
- `src/utils/RHCarousel.vue`
- `src/utils/searchBoxBackground.js`
- `src/utils/searchBoxBackgroundEvents.js`

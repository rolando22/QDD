# initial-sale
> Versión: 1.14.0 | Última actualización: 23-04-2026

Root config de Single-SPA que orquesta el flujo completo de venta inicial (Initial Sale). Es el punto de entrada de la experiencia de compra: registra, monta y gestiona el ciclo de vida de todos los micro-frontends (MFEs) desde la selección de vuelo hasta la confirmación de reserva.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.3.0`
- **LLM**: `unknown-session-model`

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Tipo | Single-SPA Root Config (NO es una app en sí) |
| Framework | single-spa 5.9.3 + single-spa-layout 1.6.0 |
| Build | Webpack 5 + Babel 7 |
| Lenguaje | JavaScript (ES2019+) |
| Package name | `@skyairline/root-config` |

> **IMPORTANTE**: Este repo NO tiene backend, NO tiene lógica de negocio, NO hace llamadas HTTP. Es puro orquestador de MFEs.

---

## Qué hace

1. Define el **layout de rutas** (`web-apps-layout.html`) — qué MFE se muonta en qué ruta
2. **Registra los MFEs** (`registerAppEngine.js`) con redirección y manejo de errores
3. **Inyecta assets** (scripts externos, CSS, Google Tag Manager, VWO)
4. **Arranca single-spa** (`skyairline-root-config.js`)

---

## Rutas y MFEs orquestados

| Ruta | MFE | Package |
|------|-----|---------|
| `/` (home) | Selector de vuelos | `@skyairline/flight-box` / `@skyairline/is-flight-selector` |
| `/seats` | Selección de asientos | `@skyairline/seats-mfe` |
| `/passenger-detail` | Formulario de pasajeros | `@skyairline/passenger-detail-mfe` |
| `/additional-services` | Ancillaries (equipaje, etc.) | `@skyairline/ancillaries-mfe` |
| `/checkout` | Proceso de pago | `@skyairline/app-retail-payment-process` |
| `/booking` | Confirmación de compra | `@skyairline/purchase-confirmation-mfe` |
| `/register` | Registro de cuenta | — |
| `/profile/*` | Perfil (wallet, puntos, etc.) | — |
| Siempre activo | Header retail | `@sky/app-retail-header` |
| Siempre activo | Footer retail | `@sky/app-retail-footer` |
| Siempre activo | Header corporativo | `@skyairline/app-business-header` |
| Siempre activo | Shopping cart | `@skyairline/app-shopping-cart` |

**Layout**: Dos columnas en la mayoría de páginas — contenido principal (izquierda) + shopping cart sidebar (derecha).

---

## Archivos clave

```
src/
├── skyairline-root-config.js   # Punto de entrada: arranca single-spa lifecycle
├── registerAppEngine.js        # Registro de MFEs con manejo de redirección y errores
├── assetsEngine.js             # Carga e inyección de assets externos
├── web-apps-layout.html        # Definición declarativa de layout y rutas (ARCHIVO CLAVE)
├── layout-styles.html          # CSS de grid layout
├── gtm.js                      # Google Tag Manager init
├── vwo.js                      # Visual Website Optimizer
└── index.ejs                   # Template Webpack
```

---

## Comunicación entre MFEs

Este root config **no se comunica directamente** con los MFEs. La comunicación entre MFEs se da por:

1. **CustomEvents** via `window.dispatchEvent()` (ej: `seatsStored`, `bagsStored`, `updateShoppingCartByFares`)
2. **Shared stores** via paquetes npm compartidos (`@skyairline/util-business-store`, `@skyairline/util-payment-management-store`)
3. **Single-spa props** — props pasados desde el root config al montar cada MFE

---

## Flujo de la venta inicial

```
/  (flight selector)
    → /seats           (seats-availability MFE)
    → /passenger-detail (passenger-detail MFE)
    → /additional-services (ancillaries-availability MFE)
    → /checkout        (app-retail-payment-process MFE)
    → /booking         (purchase-confirmation MFE)
```

El shopping cart (`@skyairline/app-shopping-cart`) está siempre visible como sidebar y se actualiza con eventos.

---

## Variables de entorno

No tiene variables de entorno propias — su configuración está en `web-apps-layout.html` con las URLs de los import maps de cada MFE.

---

## Cómo levantar localmente

```bash
npm install
npm start
# Levanta en http://localhost:9000 (port por defecto de webpack-dev-server)
```

**Nota**: Para funcionar completamente necesita que los demás MFEs estén corriendo localmente o apuntados a QA via import-map-overrides.

---

## Notas especiales

- **No tocar para cambios de negocio**: Cualquier cambio de UI o lógica de negocio va en el MFE correspondiente, NO en este repo.
- **Para agregar una nueva ruta**: Editar `web-apps-layout.html` y `registerAppEngine.js`.
- **DevTools bloqueado**: El código activamente previene la apertura del inspector del navegador en producción.
- **Canales corporativo y retail**: El routing diferencia entre flujo retail y corporativo según parámetros de URL.

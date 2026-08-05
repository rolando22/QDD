# mmb
> Versión: 2.17.0 | Última actualización: 07-07-2026

**Shell / root-config de Manage My Booking (MMB)**. Es el contenedor single-spa
que orquesta toda la experiencia post-compra: monta el header/footer, el chatbot
y los ~28 microfrontends de gestión de reservas (dashboard, búsqueda, cambio de
vuelo, servicios, asientos, pasajeros, devoluciones, reclamos, endoso, checkout
del mercado público, pago, etc.) según la ruta. No tiene lógica de negocio: enruta
y compone MFEs.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Es el contenedor raíz** de MMB: el navegador carga este shell; todo lo demás son MFEs que monta vía `System.import`
- **Orquesta ~28 MFEs**: dashboard, búsqueda, gestiones y flujos de pago/servicios
- **Análogo a**: `retail` (shell del portal público) — este es el shell del área de gestión de reservas

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Orquestador | single-spa + single-spa-layout |
| Layout | `microfrontend-layout.html` (rutas declarativas) |
| Carga de MFEs | SystemJS + import-map |
| Registro | `sky-root-config.js` + `registerAppEngine.js` |
| A/B testing | VWO (`vwo.js`) |
| Build | webpack (`webpack-config-single-spa`) |
| Package name | `@skyairline/root-config` |

---

## MFEs orquestados (~28)

| Grupo | MFEs |
|-------|------|
| Layout / comunes | `app-retail-header`, `app-retail-footer`, `app-retail-sidebar`, `util-chatbot-sdk`, `app-public-market-header`, `app-business-header` |
| Gestión MMB | `mmb-dashboard`, `mmb-search-booking`, `mmb-exchange`, `mmb-refund`, `mmb-ffn`, `mmb-update-passenger`, `mmb-claim-form`, `mmb-contact-form`, `mmb-endorsement` |
| Servicios / asientos | `ancillaries-mfe`, `ancillaries-successful`, `ancillaries-error`, `seats-mfe`, `sky-form-passengers` |
| Cuenta / auth | `app-sky-login`, `app-sky-registeraccount`, `app-retail-account-profile`, `app-retail-wallet` |
| Pago / carrito | `app-retail-payment-process`, `app-shopping-cart`, `app-public-market-checkout` |

> Lista completa: `src/microfrontend-layout.html`.

---

## Estructura principal

```
src/
├── sky-root-config.js          # registra aplicaciones single-spa + lifecycle
├── registerAppEngine.js        # motor de registro de apps
├── microfrontend-layout.html   # rutas → qué MFE se monta en cada path
├── index.ejs                   # plantilla del shell
└── vwo.js                      # integración VWO (A/B testing)
```

---

## Flujo principal

```mermaid
sequenceDiagram
    participant B as Navegador
    participant SH as mmb (shell single-spa)
    participant IM as Import-map (SystemJS)
    participant MFE as MFEs de MMB

    B->>SH: carga /mmb/... (gestión de reserva)
    SH->>IM: System.import de cada application según ruta
    IM-->>MFE: módulos single-spa
    SH->>MFE: monta header + footer + chatbot + MFE de la ruta
    Note over SH,MFE: dashboard → search / exchange / refund / seats / payment...
```

---

## Setup local

```bash
npm install
npm start
```

---

## Notas especiales

- **Punto de entrada de todo MMB**: un fallo acá tumba la gestión de reservas aunque los MFEs estén sanos.
- Integra **VWO** para experimentación A/B a nivel shell.
- Comparte MFEs de layout/auth/pago con el shell `retail` (mismos paquetes en el import-map).

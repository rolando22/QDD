# app-public-market-declaration
> Versión: 1.2.0 | Última actualización: 14-07-2026

Microfrontend de **acceso + declaración jurada** del portal de Mercado Público (compras del Estado, Chile) de Sky. Gestiona el **login** del comprador estatal y la aceptación de la **declaración jurada (sworn declaration)** obligatoria antes de operar en el canal de mercado público. Es un MFE `single-spa` de la familia mercado público.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell del portal de mercado público (single-spa).
- **Yo llamo (HTTP)** — vía APIM con subscription keys:
  - `business-login` (`VUE_APP_BUSINESS_LOGIN_BASEURL`) — autenticación del comprador estatal
  - `business-client` (`VUE_APP_BUSINESS_BUSINESS_BASEURL`) — datos de la entidad/empresa
- **Redirige a**: portal mercado público (`VUE_APP_PUBLIC_MARKET_REDIRECT_URL`) tras aceptar la declaración.

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue |
| MFE | **single-spa** (`@skyairline/app-public-market-declaration`, import-map) |
| HTTP | Axios (`api/business-client`) vía APIM |
| Build | vue-cli-service (`local`/`production`) |

---

## Estructura principal

```
src/
├── api/business-client/       # datos de empresa/entidad
├── views/
│   ├── Login.vue              # acceso del comprador estatal
│   └── Loading.vue
├── components/
│   ├── SwornDeclarationDrawer.vue   # declaración jurada (obligatoria)
│   └── ErrorDrawer.vue
```

> Las imágenes del login se parametrizan por `.env` (`VUE_APP_BUSINESS_URL_IMAGE_LOGIN_*`: additional services, bills, flexibility, manage, shipping, support).

---

## Flujo principal

```
1. Shell del portal mercado público monta el MFE
2. Usuario ingresa (Login.vue → business-login)
3. Se muestra la declaración jurada (SwornDeclarationDrawer) — requisito legal
4. Al aceptar → redirige al portal mercado público (VUE_APP_PUBLIC_MARKET_REDIRECT_URL)
```

---

## Notas especiales

- **Requisito legal**: la declaración jurada es obligatoria en compras del Estado; este MFE la materializa antes de dejar operar.
- **Login + declaración**: combina autenticación (business-login) con el consentimiento legal. Familia mercado público (`home`, `header`, `declaration`).

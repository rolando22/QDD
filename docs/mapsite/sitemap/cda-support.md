# CDA y Support — atención al pasajero

Dos roots distintos, ambos del dominio de Servicios/Atención.

---

## 1. CDA — Centro de Ayuda (público)

- **Root-config**: `cda`
- **Layout**: `cda/src/microfrontend-layout.html`
- **Redirect raíz**: `/` → `/es/chile/centro-de-ayuda`
- **Prefijo**: `/:language/:homeMarket`

```
/:language/:homeMarket
│
├── [siempre activos]
│   ├── @sky/app-retail-header (props: isCdaPage) ...... app-retail-header
│   ├── @skyairline/app-sky-login ..................... app-sky-login
│   ├── @skyairline/util-chatbot-sdk (props getChatbotProps)  util-chatbot-sdk
│   └── @sky/app-retail-footer ........................ —
│
├── (default) ── Centro de ayuda
│   └── @skyairline/cda-home .......................... cda-home
│
└── /profile ── Perfil
    ├── [sidebar] @skyairline/app-retail-sidebar ...... —
    ├── /sky-my-profile → @skyairline/app-retail-account-profile  app-retail-account-profile
    └── /wallet         → @skyairline/sky-wallet-mfe ............ —
```

Notas:

- El redirect apunta a `/es/chile/centro-de-ayuda`, pero **el layout no declara una ruta
  `centro-de-ayuda`**: cae en el `<route default>`, que monta `cda-home`. Funciona, pero la
  ruta del redirect y la del layout no se corresponden explícitamente.
- El header recibe `props="isCdaPage"` — se renderiza en modo reducido.
- Es el único portal donde `/profile/wallet` monta `@skyairline/sky-wallet-mfe` en vez de
  `app-retail-wallet`.
- Los formularios de reclamo y contacto **no viven acá**: están en MMB
  (`/claim-form`, `/contact-form`).

---

## 2. Support — home de soporte

- **Root-config**: `support`
- **Layout**: `support/src/microfrontend-layout.html`
- **Sin prefijo de idioma/mercado, sin header ni footer**

```
(default)
└── @skyairline/cdain-home ............................ support-home
```

Notas:

- Shell mínimo: una sola ruta, un solo MFE, el resto del layout son los comentarios de la
  plantilla base de single-spa.
- El paquete se llama `@skyairline/cdain-home` pero el repo es `support-home` — nombre y repo
  no coinciden, es el caso más confuso del ecosistema.

---

## MFEs del dominio Servicios sin ruta en estos roots

| Repo | Dónde se monta |
|------|----------------|
| `mmb-claim-form`, `mmb-contact-form` | [MMB](mmb.md) |
| `chat`, `app-chat` | root `chat` (ver [embebidos.md](embebidos.md)) |
| `util-chatbot-sdk` | Retail, MMB, CDA, Chat |
| `contact-web` | fuera de estos roots |
| `app-skyin-notifications` | backoffice [SKYIN](skyin.md) |
| `app-landing-refunds`, `app-landing-standby-mmb` | landings del portal [Retail](retail.md) |
| `error-page-hive` | página de error de Initial Sale, Corporativo, Mercado Público y Retail |

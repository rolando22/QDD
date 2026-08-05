# cda
> Versión: (root-config) | Última actualización: 07-07-2026

**Shell / root-config del CDA** (Centro de Ayuda / centro de atención al cliente). Contenedor
single-spa que monta el portal de ayuda: header/footer, login, perfil, wallet, chatbot y el
home del centro de ayuda (`cda-home`). Es la puerta de entrada del autoservicio de soporte.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Stack
- single-spa + single-spa-layout · SystemJS + import-map · `@skyairline/root-config`

---

## MFEs orquestados
`app-retail-header`/`-footer`/`-sidebar`, `app-sky-login`, `app-retail-account-profile`, `sky-wallet-mfe`, `util-chatbot-sdk`, `cda-home`, `@org/navbar`, `@org/settings`.

---

## Notas especiales
- Shell del **Centro de Ayuda (CDA)**; monta `cda-home` (help center). Complementa a `support`/`chat`.

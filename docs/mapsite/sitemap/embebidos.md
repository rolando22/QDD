# Shells embebidos — Availability y Chat

Dos root-config mínimos que no son portales de cara al usuario: existen para montar un MFE
suelto fuera de un flujo completo.

---

## 1. Availability

- **Root-config**: `availability`
- **Layout**: `availability/src/microfrontend-layout.html`
- **Sin prefijo de idioma/mercado, sin header ni footer**

```
(default) ................ @skyairline/seats-mfe ......... seats-availability
/additional-services ..... @skyairline/ancillaries-mfe ... ancillaries-availability
```

Shell para servir asientos y ancillaries de forma aislada — típicamente embebido en otro
contexto (app móvil, kiosco, iframe) o para desarrollo/QA de esos dos MFEs sin levantar el
Initial Sale completo.

Nota: son **los mismos MFEs** que montan Initial Sale, MMB y Mercado Público IS.

---

## 2. Chat

- **Root-config**: `chat`
- **Layout**: `chat/src/microfrontend-layout.html`
- **Prefijo**: `/:language/:homeMarket`

```
Redirecciones
├── /       → /es/chile
├── /chile  → /es/chile
└── /peru   → /es/peru

/:language/:homeMarket
└── @skyairline/util-chatbot-sdk (props: getChatbotProps) ... util-chatbot-sdk
```

Shell que solo monta el SDK del chatbot bajo el contexto de idioma y mercado. No declara
rutas internas: el chatbot se despliega y opera por sí mismo.

El mismo SDK se monta también, siempre activo, en Retail, MMB y CDA.

Repos relacionados: `app-chat` (MFE de chat), `util-chatbot-sdk` (SDK compartido).

---

## Roots que no son portales de negocio

| Repo | Qué es |
|------|--------|
| `arquitecturabase-root-config` | Plantilla base (quickstart) para crear un root-config nuevo. Su layout **no** es el de ejemplo de single-spa: trae el esqueleto estándar de Sky ya armado — redirect `/` → `/es/chile`, prefijo `/:language/:homeMarket`, header y footer siempre activos, `route default`, `/register`, `app-sky-login` y el bloque `/profile` con `sky-my-profile` y `wallet`. Es el punto de partida real de cualquier portal nuevo. |
| `root-business-feature-flags` | Librería de feature flags del canal corporativo. No tiene layout ni rutas. |

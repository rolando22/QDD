# util-chatbot-sdk
> Versión: 3.5.1 | Última actualización: 07-07-2026

**SDK del chatbot** de Sky, empaquetado como utility single-spa. Encapsula la
inicialización y renderizado del widget de chat de atención al cliente en el
portal, soportando dos proveedores: **Cognigy** (webchat actual) e **Inbenta**
(legacy). El shell (`retail`) lo monta siempre en el header y le pasa los props
del usuario/contexto; este SDK se encarga de arrancar el chat con la
configuración e idioma correctos.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consume**: el shell `retail` (`@skyairline/util-chatbot-sdk`, montado en el header) y potencialmente otros shells que necesiten chat
- **Recibe props**: contexto del usuario/chat vía `getChatbotProps` del root-config
- **Integra**: Cognigy (webchat) e Inbenta (legacy) — carga los SDKs de esos proveedores

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Empaquetado | single-spa utility (`ts-config-single-spa`, `webpack-config-single-spa-ts`) |
| Lenguaje | TypeScript |
| Chat providers | Cognigy (webchat), Inbenta (legacy) |
| Package name | `@skyairline/util-chatbot-sdk` |

---

## Estructura principal

```
src/
├── skyairline-servicios-chatbot-sdk.ts   # entrypoint del SDK (single-spa lifecycle)
├── cog/                                   # integración COGNIGY (proveedor actual)
│   ├── cognigy.ts · cognigy-css.ts
│   ├── settings/     # config por idioma: es, en, pt, shared, index
│   └── imgs/
├── inb/                                   # integración INBENTA (legacy)
│   ├── inbenta.ts
│   ├── conf/builder.ts
│   ├── css/          # estilos del widget inbenta
│   ├── images/ · fonts/
├── utils/
│   └── feature-flags.ts                   # decide proveedor/comportamiento por flag
└── types/
```

---

## Proveedores de chat

| Proveedor | Archivo | Estado | Notas |
|-----------|---------|--------|-------|
| Cognigy | `cog/cognigy.ts` + `cog/settings/*` | Actual | Webchat con settings por idioma (es/en/pt) |
| Inbenta | `inb/inbenta.ts` + `inb/conf/builder.ts` | Legacy | Incluye fuentes/estilos propios; logos MMB y mobile |

La selección entre proveedores/comportamiento se resuelve en `utils/feature-flags.ts`.

---

## Flujo principal

```
1. El shell retail monta @skyairline/util-chatbot-sdk en el header (single-spa)
2. Recibe props del usuario/contexto (getChatbotProps)
3. feature-flags.ts decide proveedor (Cognigy actual / Inbenta legacy)
4. Carga settings por idioma (es/en/pt) y arranca el webchat
5. Renderiza el botón/burbuja de chat sobre el portal
```

---

## Setup local

```bash
npm install
npm start       # dev server single-spa
npm run build
```

---

## Notas especiales

- Es **utility single-spa**, no un MFE con ruta: se monta de forma persistente junto al header, no bajo un `<route>`.
- Mantiene dos integraciones en paralelo (Cognigy + Inbenta); el flag permite migrar/rollback sin redeploy del shell.
- Relacionado con `chatbot-bl` (backend BFF del chatbot), pero este SDK es solo el frontend/widget.

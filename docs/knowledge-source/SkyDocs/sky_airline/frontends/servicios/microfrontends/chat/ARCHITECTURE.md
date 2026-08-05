# chat
> Versión: 1.0.0 | Última actualización: 07-07-2026

**Shell / root-config del chat** (`@skyairline/root-chat`). Es un contenedor
single-spa mínimo cuyo único propósito es montar el widget de chat de atención
(`util-chatbot-sdk`) de forma standalone. Permite embeber el chatbot fuera del
portal principal (ej: páginas o contextos donde se necesita solo el chat).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Es un shell single-spa**: monta `@skyairline/util-chatbot-sdk` (el SDK del chatbot)
- **Orquesta**: 1 MFE (`util-chatbot-sdk`) — es el shell más pequeño del ecosistema

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Orquestador | single-spa + single-spa-layout |
| Carga de MFEs | SystemJS + import-map |
| Build | webpack (`webpack-config-single-spa`) |
| Package name | `@skyairline/root-chat` |

---

## MFEs orquestados

| MFE | Rol |
|-----|-----|
| `@skyairline/util-chatbot-sdk` | Widget de chat (Cognigy/Inbenta) — ver su `ARCHITECTURE.md` |

---

## Flujo principal

```
1. El navegador carga el shell chat (single-spa)
2. System.import("@skyairline/util-chatbot-sdk")
3. Monta el widget de chat de atención (Cognigy actual / Inbenta legacy)
```

---

## Setup local

```bash
npm install
npm start
```

---

## Notas especiales

- Shell **standalone del chat**: a diferencia de `retail`/`mmb` (que montan el chatbot dentro del portal), este shell existe para servir el chat de forma independiente.
- Toda la lógica del chat vive en `util-chatbot-sdk` (frontend) + `chatbot-bl` (backend); este repo solo lo hostea.

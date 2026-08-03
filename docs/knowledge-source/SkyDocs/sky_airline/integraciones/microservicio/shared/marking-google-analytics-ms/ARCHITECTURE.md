# marking-google-analytics-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **marcado/tracking hacia Google Analytics** (server-side). Envía los
eventos del negocio (por ejemplo, eventos de orden) a Google Analytics desde el backend,
para el tracking de conversión server-side (más confiable que el del navegador).

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: flujos que reportan eventos (orden) — HTTP
- **Llamo a**: Google Analytics (Measurement Protocol, server-side)

---

## Stack
- Node.js + NestJS · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `order-event` | Envía el evento de orden a Google Analytics |

---

## Flujo principal
```
1. Flujo de venta → reporta order-event
2. envía el evento a Google Analytics (server-side)
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Tracking **server-side** de conversión (GA). Complementa al MFE `utils-marking-google-analytics` (client-side).

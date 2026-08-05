# ivr-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio del **IVR / voicebot** (atención telefónica automatizada). Provee al IVR
la información que necesita durante una llamada: reservas del cliente (por DNI), prioridad
de atención, datos de loyalty, y permite disparar el pago o el voicebot. Es el backend de
la atención por teléfono.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: la plataforma IVR/voicebot (HTTP `v1/priority`, `v1/by-dni`)
- **Llamo a**: `booking-bl`, `sky-loyalty-ms`, `service-notification-ms`, `customer-rfm`

---

## Stack
- Node.js + NestJS · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `get-reservations` / `get-ivr-info` | Reservas e info para el IVR |
| `get-loyalty` | Datos de loyalty del llamante |
| `send-payment` / `voicebot` | Dispara pago / voicebot |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/v1/priority` | Prioridad de atención |
| `GET`  | `/v1/by-dni` | Reservas/info por DNI |

---

## Flujo principal
```
1. IVR (llamada) → GET /v1/by-dni
2. get-reservations + get-loyalty → info del cliente
3. voicebot / send-payment → autoatención
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Backend de la **atención telefónica** (IVR/voicebot); usa `customer-rfm` para priorizar. Complementa a `notification-services-bl` (WhatsApp).

# corporate-order-bl
> Versión: (bl/ms) | Última actualización: 07-07-2026

Capa de negocio de **órdenes corporativas**. Crea y consulta las órdenes de venta del canal B2B. Es el registro de orden del canal corporativo.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: checkout corporativo (HTTP `v1/order`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `create-order` / `get-order` | Crea/consulta orden corporativa |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/order` | Crear orden |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Órdenes del canal **B2B**; par con `corporate-purchase-bl`/`-booking-bl`. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).

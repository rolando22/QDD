# corporate-promotion-bl
> Versión: (bl/ms) | Última actualización: 07-07-2026

Capa de negocio de **promociones corporativas**. Gestiona las promociones del canal B2B: consulta por nombre/empresa, marca uso, agrega usos restantes y notifica (primera compra). Es el motor de promos del canal corporativo.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: venta corporativa (HTTP `v1/business/promotion/*`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `get-promotion-by-name` / `get-business-promotion-by-id` | Consulta de promos |
| `add-remaining-uses` / `set-notified-business` | Usos / notificación |
| `send-first-purchase-mail` | Email primera compra |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/business/promotion/used` | Marca promo usada |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Promociones del **B2B**; complementa a `incentives-engine`/`corporate-discount-ms`. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).

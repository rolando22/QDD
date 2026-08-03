# corporate-purchase-bl
> Versión: (bl/ms) | Última actualización: 07-07-2026

Capa de negocio de **compras corporativas**. Registra la compra de una empresa (asociándola a su cuenta/convenio). Es el registro de compra del canal B2B.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: checkout corporativo (HTTP `v1/purchase`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `register-purchase` | Registra la compra corporativa |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/purchase` | Registrar compra |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Registro de **compra B2B**; complementa a `corporate-order-bl`/`-booking-bl`. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).

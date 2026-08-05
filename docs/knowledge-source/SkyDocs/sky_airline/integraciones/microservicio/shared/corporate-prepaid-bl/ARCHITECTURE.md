# corporate-prepaid-bl
> Versión: (bl/ms) | Última actualización: 07-07-2026

Capa de negocio de **prepago corporativo**. Gestiona el envío de emails de prepago (recarga de saldo/convenio prepago) a las empresas. Es una pieza del modelo prepago del canal B2B.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: flujos de prepago corporativo (HTTP `v1/send-prepaid-email`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Descripción |
|-----------|-------------|
| `send-prepaid-email` | Envía email de prepago |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/v1/send-prepaid-email` | Enviar email prepago |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Modelo **prepago** B2B (recarga/convenio). Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).

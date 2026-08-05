# servicios-notification-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **notificación de comprobantes** (dominio servicios). Envía el
recibo/comprobante por email al pasajero, con validación de seguridad. Es una pieza
de notificación específica del área de servicios.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: flujos de servicios que envían recibos (HTTP `receipt/v1/send`)
- **Llamo a**: `notification` (`notification.client`), `security` (`security.client`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `send-receipt-by-email` | `POST receipt/v1/send` | Envía el recibo por email (con validación de seguridad) |

---

## HTTP API

**Base path**: `/receipt`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/receipt/v1/send` | Enviar recibo por email |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| Notification | `notification.client` | Envío del email |
| Security | `security.client` | Validación de seguridad |

---

## Flujo principal

```
1. Servicio → POST /receipt/v1/send
2. security → valida
3. notification → envía el recibo por email
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

---

## Notas especiales

- Notificación específica de **recibos** del dominio servicios; convive con `send-receipt-ms` (recupera de Sabre) y el `notification-ms` global.

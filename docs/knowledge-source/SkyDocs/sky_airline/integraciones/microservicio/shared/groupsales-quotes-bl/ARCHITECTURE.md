# groupsales-quotes-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **cotizaciones de ventas de grupos**. Crea el ticket/solicitud de
cotización para una venta grupal (viaje de grupo que requiere cotización manual/comercial),
integrándose con la gestión de servicios/tickets. Es el inicio del flujo de ventas de
grupos.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: portal/canal de grupos (HTTP `v1/ticket`)
- **Llamo a**: `servicemanagement` (tickets); usa AMQP

---

## Stack
- Node.js + NestJS · RabbitMQ · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `create-ticket` | `POST v1/ticket` | Crea el ticket de cotización de grupo |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/ticket` | Crear ticket de cotización grupal |

---

## Flujo principal
```
1. Solicitud de grupo → POST /v1/ticket
2. servicemanagement → crea el ticket/caso de cotización
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Inicia la **cotización de ventas grupales** (ticket comercial). Par con `groups-booking-bl` (reserva) y `skyin-groups-booking` (backoffice).

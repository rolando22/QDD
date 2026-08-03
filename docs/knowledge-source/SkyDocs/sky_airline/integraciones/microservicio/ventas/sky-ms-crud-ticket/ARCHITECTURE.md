# sky-ms-crud-ticket
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio **CRUD de e-Ticket** — capa de datos del dominio de tickets/bundles de
venta. Express (no NestJS). Administra bundles (paquetes de servicios), métodos de
pago, variables de entorno, logs, jobs y healthcheck. Es la base de datos-con-API de
la configuración del e-Ticket.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consultan**: `sky-ticket-api` (fachada) y flujos de venta que necesitan bundles/métodos de pago
- **Dominio**: `ventas`

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | **Express** (no NestJS) — `controllers/`, `routes/` |
| Base de datos | MongoDB (Mongoose) |

---

## Entidades / controllers (CRUD)

| Área | Controllers |
|------|-------------|
| Bundles | `bundle-controller` |
| Métodos de pago | `payment-method-controller` |
| Config / entorno | `environment-controller` |
| Jobs / logs | `job-file-controller`, `logs-controller` |
| Dashboard / health | `dashboard-controller`, `healthcheck-controller` |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant API as sky-ticket-api
    participant CT as sky-ms-crud-ticket (Express)
    participant DB as MongoDB

    API->>CT: CRUD bundles / payment-method / environment
    CT->>DB: persiste/consulta
```

---

## Setup local

```bash
npm install
npm start
```

---

## Notas especiales

- Express clásico. Es la **capa de datos** del e-Ticket; su fachada es `sky-ticket-api` (mismo set de controllers).
- Relacionado con `brand-products-ms` y los bundles del flujo de venta.

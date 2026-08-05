# sky-ticket-api
> Versión: (ms) | Última actualización: 07-07-2026

**API de e-Ticket** — la fachada del dominio de tickets/bundles de venta. Express
(no NestJS). Expone los bundles, métodos de pago, variables de entorno, logs y jobs
a los consumidores, apoyándose en la capa de datos `sky-ms-crud-ticket`. Es el
punto de acceso a la configuración del e-Ticket para el flujo de venta.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: flujos de venta que necesitan bundles/métodos de pago del e-Ticket
- **Llamo a**: `sky-ms-crud-ticket` (capa de datos)
- **Dominio**: `ventas`

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | **Express** (no NestJS) — `controllers/`, `routes/` |
| Base de datos | MongoDB (Mongoose) |

---

## Entidades / controllers

| Área | Controllers |
|------|-------------|
| Bundles | `bundle-controller` |
| Métodos de pago | `payment-methods-controller` |
| Config / entorno | `environment-controller` |
| Jobs / logs | `jobs-controller`, `logs-controller` (`app-logs`) |
| Dashboard / health | `dashboard-controller`, `healthcheck-controller` |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant VS as Flujo de venta
    participant API as sky-ticket-api (Express)
    participant CT as sky-ms-crud-ticket

    VS->>API: consulta bundles / métodos de pago
    API->>CT: CRUD de datos
    API-->>VS: configuración del e-Ticket
```

---

## Setup local

```bash
npm install
npm start
```

---

## Notas especiales

- Express clásico. Es la **fachada (API)** del e-Ticket; `sky-ms-crud-ticket` es su capa de datos (mismo set de entidades).
- Nombres de paquete: `SKY-eTicket-API`.

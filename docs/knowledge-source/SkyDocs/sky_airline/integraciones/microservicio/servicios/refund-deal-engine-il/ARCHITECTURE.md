# refund-deal-engine-il
> Versión: (il) | Última actualización: 07-07-2026

**Capa de integración con el Deal Engine de devoluciones.** Cotiza cuánto se le
devuelve al pasajero (`quoteRefund`) y ejecuta la devolución (`executeRefund`)
contra el motor de reglas/cálculo externo (Deal Engine). Es el cerebro que decide el
monto de cada refund; lo consume `register-refund-bl`.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `register-refund-bl`, `mmb-refund` (cotización de devolución) — HTTP `deal-engine/*`
- **Llamo a**: Deal Engine (`deal-engine.client`)
- Ver [flujo-devoluciones.md](../../../../flujos/flujo-devoluciones.md)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Auth: `@skyairline/lib-auth`
- HTTP client: axios
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `create-quote-deal-engine` | `POST deal-engine/quoteRefund` | Cotiza el monto de la devolución |
| (execute) | `POST deal-engine/executeRefund` | Ejecuta la devolución cotizada |

---

## HTTP API

**Base path**: `/deal-engine`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/deal-engine/quoteRefund` | Cotizar devolución |
| `POST` | `/deal-engine/executeRefund` | Ejecutar devolución |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| Deal Engine | `deal-engine.client` | Cotización/ejecución de la devolución |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant RR as register-refund-bl / mmb-refund
    participant DE as refund-deal-engine-il
    participant ENGINE as Deal Engine

    RR->>DE: POST /deal-engine/quoteRefund
    DE->>ENGINE: cotiza (reglas + cálculo)
    ENGINE-->>RR: monto a devolver
    RR->>DE: POST /deal-engine/executeRefund
    DE->>ENGINE: ejecuta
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

- **Pieza central del cálculo de devoluciones**: el "cuánto se devuelve" lo decide el Deal Engine. Es el `refund-deal-engine-il` referenciado en [flujo-devoluciones.md](../../../../flujos/flujo-devoluciones.md).

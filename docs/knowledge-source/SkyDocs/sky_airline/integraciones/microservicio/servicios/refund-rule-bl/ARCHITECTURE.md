# refund-rule-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **reglas de devolución**. Dado un contexto (reserva, pasajero,
estación, segmento de cliente RFM), valida qué reglas de devolución aplican y si el
pasajero es elegible para un refund y bajo qué condiciones. Es el que `mmb-refund`
consulta para mostrar las condiciones de devolución.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `mmb-refund`, flujos de devolución (HTTP `rules/v1(v2)/validate`)
- **Llamo a**: `refund-rule-ms` (motor), `booking-bl`/`booking-ms`, `ops-crud-station`, `sky-corporate`, `customer-rfm`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `get-refund-rules` | `POST rules/v1/validate` | Valida reglas de devolución (v1) |
| `get-refund-rules-v2` | `POST rules/v2/validate` | Valida reglas (v2, con segmentación RFM) |

---

## HTTP API

**Base path**: `/rules`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/rules/v1/validate` · `/rules/v2/validate` | Validar reglas de devolución |

---

## Dependencias externas (HTTP)

| Servicio | Uso |
|----------|-----|
| `refund-rule-ms` | Motor de reglas |
| `booking-bl` / `booking-ms` | Datos de la reserva |
| `ops-crud-station` | Estación/aeropuerto |
| `sky-corporate` | Contexto corporativo |
| `customer-rfm` | Segmentación de cliente (RFM) |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant MR as mmb-refund
    participant RB as refund-rule-bl
    participant RM as refund-rule-ms

    MR->>RB: POST /rules/v2/validate (reserva/pasajero)
    RB->>RM: evalúa reglas
    RB-->>MR: condiciones de devolución aplicables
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

- Define **si y cómo** se puede devolver (elegibilidad/condiciones); el **cuánto** lo cotiza `refund-deal-engine-il`. Backend de las condiciones de `mmb-refund`. Ver [flujo-devoluciones.md](../../../../flujos/flujo-devoluciones.md).

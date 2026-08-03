# refund-rule-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio **motor de reglas de devolución**. Almacena y evalúa las reglas de
refund (elegibilidad, ventanas de tiempo, penalidades) que definen las condiciones
de una devolución. Es el engine que consulta `refund-rule-bl`.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `refund-rule-bl` (HTTP `engine/*`)
- **Persisto**: las reglas de devolución en MongoDB

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — reglas de devolución
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `get-validation-rules` | Obtiene las reglas de validación aplicables |
| `validate-refund-rules` | Evalúa las reglas contra el contexto |

---

## HTTP API

| Base path | Endpoints |
|-----------|-----------|
| `/engine` | validación de reglas |
| `/v1/home` | healthcheck |

---

## Flujo principal

```
1. refund-rule-bl → /engine (contexto de la reserva)
2. get-validation-rules → reglas aplicables
3. validate-refund-rules → resultado (elegible + condiciones)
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

- Motor (**MS**) del par con `refund-rule-bl` (orquesta + enriquece con booking/RFM). Guarda el catálogo de reglas de devolución.

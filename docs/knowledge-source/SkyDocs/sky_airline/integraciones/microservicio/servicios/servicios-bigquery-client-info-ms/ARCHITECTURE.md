# servicios-bigquery-client-info-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **consulta de información de cliente en BigQuery**. Dado un DNI,
consulta en BigQuery si el cliente tiene afectaciones (vuelos afectados por
disrupciones) y devuelve esa información. Es el puente de lectura hacia el data
warehouse (BigQuery) para datos de cliente/afectaciones.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: atención/afectaciones que necesitan saber si un cliente está afectado (HTTP `get-affectation`)
- **Llamo a**: Google BigQuery (data warehouse)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) + BigQuery (consulta analítica)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `get-affectation-by-dni` | `POST /get-affectation` | Consulta afectaciones del cliente por DNI en BigQuery |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/get-affectation` | Afectaciones por DNI |

---

## Dependencias externas

| Servicio | Uso |
|----------|-----|
| Google BigQuery | Consulta de afectaciones/info de cliente |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant AT as Atención / afectaciones
    participant BQ as servicios-bigquery-client-info-ms
    participant GBQ as Google BigQuery

    AT->>BQ: POST /get-affectation (DNI)
    BQ->>GBQ: consulta afectaciones del cliente
    GBQ-->>BQ: resultado
    BQ-->>AT: afectaciones del cliente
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

- Puente de lectura hacia **BigQuery** (analytics) para info de cliente. Se relaciona con `register-affectation-bl` ([flujo-afectaciones.md](../../../../flujos/flujo-afectaciones.md)) pero por la vía del data warehouse.

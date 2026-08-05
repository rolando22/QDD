# servicing-city-code-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **códigos de ciudad de servicio (servicing city code)**. Resuelve
el código de ciudad "de servicio" asociado a un aeropuerto/ruta — el código que
agrupa aeropuertos de una misma ciudad para efectos de gestión (ej: EZE/AEP →
Buenos Aires). Lo consumen los buscadores y MMB.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `mmb-search-booking`, buscadores (HTTP `/v1/servicing/city`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — catálogo de servicing city codes
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/servicing/city` | Resolver servicing city code |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant FE as mmb-search-booking / buscador
    participant SC as servicing-city-code-ms
    participant DB as MongoDB

    FE->>SC: POST /v1/servicing/city (aeropuerto)
    SC->>DB: resuelve el código de ciudad de servicio
    SC-->>FE: servicing city code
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

- Catálogo pequeño y transversal: agrupa aeropuertos por ciudad. Consumido por `mmb-search-booking` ([flujo-mmb.md](../../../../flujos/flujo-mmb.md)) y buscadores.
- Complementa a `airport-route-ms` (aeropuertos/rutas).

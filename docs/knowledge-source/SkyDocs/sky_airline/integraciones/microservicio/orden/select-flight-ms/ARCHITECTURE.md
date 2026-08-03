# select-flight-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **selección de vuelo** contra Sabre. Recibe la elección de vuelo/
tarifa del pasajero y la registra/valida en Sabre (crea el pricing/selección en la
sesión del GDS), preparando la reserva para continuar hacia pasajeros y pago. Es el
paso que fija el vuelo elegido en Sabre.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: el flujo de venta tras elegir vuelo (`is-flight-selector`) — HTTP `v1/select-flight`
- **Llamo a**: Sabre (`sabre.client`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose)
- Integración: Sabre (`sabre.client`, `sabre.helper`)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `select-flight` | `POST v1/select-flight` | Registra/valida la selección de vuelo en Sabre |

---

## HTTP API

**Base path**: `/v1/select-flight`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/select-flight` | Seleccionar vuelo (Sabre) |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant FE as is-flight-selector
    participant SF as select-flight-ms
    participant SAB as Sabre

    FE->>SF: POST /v1/select-flight (vuelo/tarifa)
    SF->>SAB: fija la selección/pricing en la sesión
    SF-->>FE: confirmación (listo para pasajeros/pago)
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

- Paso intermedio del **flujo de compra**: entre elegir vuelo y cargar pasajeros. Ver [flujo-compra.md](../../../../flujos/flujo-compra.md).

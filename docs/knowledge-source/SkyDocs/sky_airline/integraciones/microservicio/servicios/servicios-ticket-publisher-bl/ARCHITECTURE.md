# servicios-ticket-publisher-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio **publicadora de tickets**. Expone un endpoint que publica el ticket
(caso de atención) hacia el resto del pipeline de tickets/Salesforce. Es el "lado
publisher" del procesamiento de tickets del dominio servicios.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: flujos de atención que generan tickets (HTTP `v1/ticket/publish`)
- **Publico**: el ticket hacia el pipeline (`servicios-ticket-mapping-bl` / `servicios-salesforce-integration-ms`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose)
- Mensajería: `@golevelup/nestjs-rabbitmq`
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `ticket-publisher` | `POST v1/ticket/publish` | Publica el ticket al pipeline |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/ticket/publish` | Publicar ticket |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant AT as Atención
    participant PUB as servicios-ticket-publisher-bl
    participant MAP as servicios-ticket-mapping-bl
    participant SF as servicios-salesforce-integration-ms

    AT->>PUB: POST /v1/ticket/publish
    PUB->>MAP: mapea el ticket
    MAP->>SF: crea el caso en Salesforce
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

- Parte del **pipeline de tickets** del dominio servicios: publisher → mapping → salesforce-integration. Complementa a `servicios-ticket-management-bl`/`-ms`.

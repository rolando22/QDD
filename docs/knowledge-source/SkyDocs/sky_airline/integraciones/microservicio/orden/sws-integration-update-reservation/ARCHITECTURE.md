# sws-integration-update-reservation
> Versión: 1.2.0 | Última actualización: 07-07-2026

Capa de integración (SWS) para **actualizar la reserva en Sabre** — específicamente
el **time limit** (límite de tiempo de la reserva). Wrapper fino sobre el web
service de Sabre que modifica el ticketing/price time limit de un PNR, usado para
extender o ajustar la vigencia de la reserva.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `public-market-bookings` (subscriber), flujos que retienen la reserva (HTTP `/v1/time-limit`)
- **Llamo a**: Sabre Web Services (SOAP — update reservation)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Integración: Sabre Web Services (SOAP/XML — `sws-xml-config`)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

> El `package.json` tiene un typo en el nombre: `sws-integration-update-reservationn`.

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `update-time-reservation` | `POST /v1/time-limit` | Actualiza el time limit de la reserva en Sabre |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/time-limit` | Actualizar el time limit del PNR |

---

## Integración Sabre (SOAP)

Cliente `sws-update-reservation.client` + configuración XML (`sws-xml-config`) para la operación de actualización de reserva.

---

## Flujo principal

```mermaid
sequenceDiagram
    participant C as public-market-bookings / flujo de retención
    participant IL as sws-integration-update-reservation
    participant SAB as Sabre WS

    C->>IL: POST /v1/time-limit (PNR + nuevo límite)
    IL->>SAB: update reservation (SOAP)
    SAB-->>IL: confirmación
    IL-->>C: resultado
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/sws-integration-update-reservation.yml`

---

## Notas especiales

- **IL fino sobre SOAP**: un endpoint (`time-limit`), un caso de uso.
- Solapamiento funcional con `wallet-pnr-duration-ms` (que también actualiza el ticketing time limit vía Sabre/Galaxy) — verificar cuál es el canal vigente por contexto.
- Typo consolidado en el package name (`reservationn`).

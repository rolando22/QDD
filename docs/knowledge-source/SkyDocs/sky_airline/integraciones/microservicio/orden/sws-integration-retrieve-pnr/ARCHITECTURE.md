# sws-integration-retrieve-pnr
> Versión: 2.0.1 | Última actualización: 07-07-2026

Capa de integración (SWS = Sabre Web Services) para **recuperar un PNR** vía SOAP.
Es un wrapper fino sobre el web service de Sabre `GetReservation`: recibe un PNR,
arma el sobre SOAP con los headers de seguridad, lo consulta en Sabre y devuelve
la reserva. Aísla al ecosistema del XML/SOAP de Sabre para la lectura de PNR.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `pnr-information-init`, `register-affectation-bl`, `get-reservation-bff`, flujos que necesitan el PNR crudo de Sabre (HTTP `GET /pnr`)
- **Llamo a**: Sabre Web Services (SOAP — `GetReservation`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Integración: Sabre Web Services (SOAP/XML — builders y security headers propios)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `find-pnr` | `GET /pnr` | Recupera la reserva (PNR) desde Sabre vía SOAP |

---

## HTTP API

**Base path**: `/pnr`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/pnr` | Recuperar PNR (por parámetros de query) |

---

## Integración Sabre (SOAP)

Cliente SOAP propio (`soap-clients/`): `get-reservation.client`, `soap-client`, `soap-body` / `get-reservation.soap-body`, `soap-xml.builder`, `message-header-provider` / `message-header`, `sabre-security-header`, `sabre-soap-ws-exception`.

Servicio Sabre: **GetReservation** (recupera la reserva por PNR).

---

## Flujo principal

```mermaid
sequenceDiagram
    participant C as pnr-information-init / get-reservation-bff
    participant IL as sws-integration-retrieve-pnr
    participant SAB as Sabre WS (GetReservation)

    C->>IL: GET /pnr?pnr=...
    IL->>IL: arma sobre SOAP + security header
    IL->>SAB: GetReservation (SOAP)
    SAB-->>IL: reserva (XML)
    IL-->>C: PNR parseado
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/sws-integration-retrieve-pnr.yml`

---

## Notas especiales

- **IL fino sobre SOAP**: un endpoint, un caso de uso. Parte del set de wrappers SWS del dominio orden (`sws-integration-*`).
- Complementa a `pnr-information-init` (que lo consume junto con otras inicializaciones).

# pnr-information-init
> Versión: 3.0.0 | Última actualización: 07-07-2026

Servicio de **recuperación e inicialización de PNR** contra Sabre DC (Digital
Connect). Es el punto de entrada para obtener la información de una reserva (PNR)
y para **inicializar** los flujos que operan sobre ella: cambio de vuelo
(exchange), agregado de servicios (ancillaries) y cancelación. Prepara el contexto
Sabre necesario para que otros servicios/MFEs actúen sobre la reserva.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `get-reservation-bff`, `register-refund-bl`, `chatbot-bl`, MFEs de MMB (recuperar/inicializar PNR)
- **Llamo a**: Sabre DC (Digital Connect — `platform_sabre`, `dc-cert.skyairline.com`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) configurado (uso marginal)
- Integración: Sabre DC (Digital Connect)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `find-pnr` | `GET /v1/pnr` | Recupera la información del PNR |
| `exchange` | `GET /v1/pnr/exchange/initialize` · `GET /v1/pnr/ancillaries/initialize` | Inicializa contexto Sabre para cambio de vuelo / servicios |
| `cancel-initialize` | `POST /pnr/cancel/initialize` | Inicializa el flujo de cancelación |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/v1/pnr` | Recuperar PNR |
| `GET`  | `/v1/pnr/exchange/initialize` | Inicializar cambio de vuelo |
| `GET`  | `/v1/pnr/ancillaries/initialize` | Inicializar agregado de servicios |
| `POST` | `/pnr/cancel/initialize` | Inicializar cancelación |

---

## Dependencias externas (HTTP)

| Servicio | Config key URL | Valor QA | Uso |
|----------|----------------|----------|-----|
| Sabre DC (Digital Connect) | `platform_sabre.uri` | `https://dc-cert.skyairline.com` | Recuperar PNR e inicializar flujos (exchange `/v4/dc/pnr/exchange`) |

Clientes: `find-pnr.client`, `retrieve-pnr.client`, `exchange.client`.

---

## Flujo principal

```mermaid
sequenceDiagram
    participant FE as MFE MMB / get-reservation-bff
    participant PNR as pnr-information-init
    participant SAB as Sabre DC

    FE->>PNR: GET /v1/pnr (recuperar reserva)
    PNR->>SAB: retrieve PNR (Digital Connect)
    SAB-->>PNR: datos del PNR
    FE->>PNR: GET /v1/pnr/exchange/initialize
    PNR->>SAB: inicializa contexto de cambio
    PNR-->>FE: contexto listo para operar
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/pnr-information-init.yml`

---

## Notas especiales

- Es una pieza **muy consumida**: casi todos los flujos post-compra (cambio, servicios, cancelación, devolución) arrancan recuperando/inicializando el PNR acá.
- Relacionado con `sabre-session-manager-client` (manejo de sesión Sabre DC).

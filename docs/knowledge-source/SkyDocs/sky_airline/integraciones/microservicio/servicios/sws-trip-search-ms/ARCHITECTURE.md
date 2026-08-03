# sws-trip-search-ms
> Versión: 1.2.1 | Última actualización: 07-07-2026

Capa de integración (SWS) para **buscar vuelos/viajes en Sabre** vía SOAP. Wrapper
sobre el web service de búsqueda de Sabre: gestiona la sesión (create/close), envía
los criterios de vuelo y devuelve las opciones disponibles. Es el buscador de
vuelos "crudo" contra Sabre que consumen los flujos de reacomodación y cambio.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `register-affectation-bl` (reacomodación), flujos de cambio/búsqueda avanzada (HTTP `GET /v1/trip/search/flights`)
- **Llamo a**: Sabre (SOAP — data flight search, con manejo de sesión)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Integración: Sabre (SOAP/XML — `sabre-data-flight.client`, `session-sabre.client`)
- Mensajería: `@golevelup/nestjs-rabbitmq` (declarado)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `trip-search-flight` | `GET /v1/trip/search/flights` | Busca vuelos en Sabre según criterios |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/v1/trip/search/flights` | Búsqueda de vuelos (Sabre) |

---

## Integración Sabre (SOAP)

| Cliente | Uso |
|---------|-----|
| `session-sabre.client` | create/close session (`create-session-sabre.json`, `close-session-sabre.json`) |
| `sabre-data-flight.client` | Búsqueda de vuelos con criterios (`sabre-flight-criteria.json`) |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant C as register-affectation-bl / cambio
    participant IL as sws-trip-search-ms
    participant SAB as Sabre

    C->>IL: GET /v1/trip/search/flights (criterios)
    IL->>SAB: create session
    IL->>SAB: search flights (criteria)
    SAB-->>IL: opciones de vuelo
    IL->>SAB: close session
    IL-->>C: vuelos disponibles
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/sws-trip-search-ms.yml`

---

## Notas especiales

- Buscador de vuelos **directo contra Sabre** (SOAP); distinto de los buscadores de shopping (fare-quoting/lowest-fares) del flujo de venta retail.
- Gestiona explícitamente la **sesión Sabre** (create/close) por request.

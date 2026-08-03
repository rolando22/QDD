# wallet-pnr-duration-ms
> Versión: 1.0.0 | Última actualización: 07-07-2026

Microservicio que **actualiza el límite de tiempo (ticketing time limit) de un
PNR** en Sabre. Extiende/ajusta la fecha límite de emisión del ticket de una
reserva, típicamente para pagos diferidos o retención de la reserva mientras se
completa el pago. Aísla la operación Sabre (SOAP/Galaxy) detrás de un endpoint
simple.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: flujos de wallet/pago que retienen la reserva (HTTP `update-ticket-limit/:pnr`)
- **Llamo a**: Sabre (vía `galaxy.client` — SOAP: retrieve PNR, retrieve security token, update ticket limit)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) configurado
- Mensajería: `@golevelup/nestjs-rabbitmq` (declarado)
- Integración: Sabre (SOAP/XML — Galaxy)
- Auth: `@skyairline/lib-auth`, `@nestjs/jwt`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `update-ticket-limit` | `POST update-ticket-limit/:pnr` | Actualiza el ticketing time limit del PNR en Sabre |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/update-ticket-limit/:pnr` | Actualizar límite de emisión del ticket |

---

## Dependencias externas (SOAP)

| Servicio | Cliente | Operaciones |
|----------|---------|-------------|
| Sabre (Galaxy) | `galaxy.client` | `retrieve-pnr`, `retrieve-security-token`, `update-ticket-limit` (XML/SOAP) |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant WAL as Wallet / pago diferido
    participant PD as wallet-pnr-duration-ms
    participant SAB as Sabre (Galaxy)

    WAL->>PD: POST /update-ticket-limit/:pnr
    PD->>SAB: retrieve security token + retrieve PNR
    PD->>SAB: update ticket time limit
    SAB-->>PD: confirmación
    PD-->>WAL: nuevo límite aplicado
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-pnr-duration-ms.yml`

---

## Notas especiales

- Servicio pequeño y muy específico: extiende el TTL de emisión para **no perder la reserva** mientras se procesa un pago diferido/pendiente.

# refund-publisher-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio **publicador de devoluciones hacia el wallet**. Expone un endpoint que
publica en RabbitMQ el evento de devolución para que el wallet lo procese
(reintegro). Desacopla al que solicita la devolución del wallet que la ejecuta.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: flujos de devolución (HTTP `v1/refund-pub/wallet/publish`)
- **Publico** (RabbitMQ): evento de devolución hacia el wallet (`wallet-refund-bl`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Mensajería: `@golevelup/nestjs-rabbitmq` (publisher)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/refund-pub/wallet/publish` | Publica la devolución hacia el wallet |

---

## Flujo principal

```
1. Flujo de devolución → POST /v1/refund-pub/wallet/publish
2. Publica evento a RabbitMQ
3. El wallet (wallet-refund-bl) consume y ejecuta el reintegro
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

- Publisher del puente **devoluciones → wallet**. Par conceptual con `refund-travel-voucher-ms` (publica hacia travel voucher). Ver [flujo-devoluciones.md](../../../../flujos/flujo-devoluciones.md).

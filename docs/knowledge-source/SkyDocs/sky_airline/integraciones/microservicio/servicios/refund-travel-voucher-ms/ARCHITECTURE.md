# refund-travel-voucher-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio que **registra la devolución como travel voucher**. Guarda/publica la
devolución cuando el reintegro se hace en forma de voucher de viaje (en vez de dinero
al medio de pago), para que el wallet lo emita. Es una de las modalidades de refund.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: flujos de devolución que reintegran como voucher (HTTP `v1/refund-travel-voucher/wallet/publish`)
- **Downstream**: wallet (emisión del voucher)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `save-refund-travel-voucher` | `POST v1/refund-travel-voucher/wallet/publish` | Guarda/publica la devolución como travel voucher |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/refund-travel-voucher/wallet/publish` | Devolución como travel voucher |

---

## Flujo principal

```
1. Devolución con modalidad "travel voucher" → POST .../wallet/publish
2. save-refund-travel-voucher → guarda/publica
3. El wallet emite el travel voucher (wallet-giftcard-ms)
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

- Modalidad **travel voucher** del reintegro (vs dinero al medio de pago). Se conecta con `wallet-giftcard-ms` (emisión) y `servicios-voucher-expiration-bl`. Ver [flujo-devoluciones.md](../../../../flujos/flujo-devoluciones.md) y [flujo-giftcards-vouchers.md](../../../../flujos/flujo-giftcards-vouchers.md).

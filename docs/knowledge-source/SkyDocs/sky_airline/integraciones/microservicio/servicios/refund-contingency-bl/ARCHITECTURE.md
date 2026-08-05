# refund-contingency-bl
> Versión: (bl) | Última actualización: 07-07-2026

Capa de negocio de **contingencia de devoluciones**. Maneja los casos de resultado de
la devolución hacia el wallet: éxito, fallo, y fallo del travel voucher. Es el
suscriptor que cierra el lazo de la devolución en el wallet y activa la contingencia
cuando algo falla.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Upstream mío** (RabbitMQ): resultados de devolución del wallet (`refund-request-success`, `refund-request-failed`)
- **Downstream**: notificaciones/contingencia según resultado

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Mensajería: `@golevelup/nestjs-rabbitmq` (consumers) — sin controllers HTTP
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `refund-wallet-success` | Devolución al wallet exitosa |
| `refund-wallet-failed` | Devolución al wallet fallida → contingencia |
| `refund-travel-voucher-failed` | Fallo al emitir travel voucher → contingencia |

---

## RabbitMQ (Consume)

Suscribe los eventos de resultado de devolución (`refund-request-success.message` / `refund-request-failed.message`, exchange/routing por config).

---

## Flujo principal

```mermaid
sequenceDiagram
    participant WAL as wallet (resultado de refund)
    participant BUS as RabbitMQ
    participant CB as refund-contingency-bl

    WAL->>BUS: refund-request-success / failed
    BUS->>CB: consume
    alt éxito
        CB->>CB: refund-wallet-success
    else fallo
        CB->>CB: refund-wallet-failed / travel-voucher-failed (contingencia)
    end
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

- Cierra el lazo de la devolución en el wallet y **maneja los fallos** (contingencia). Suscriptor puro. Ver [flujo-devoluciones.md](../../../../flujos/flujo-devoluciones.md).

# sky-purchase-sabre-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio de **compra/emisión en Sabre** desde el wallet. Ejecuta la compra
final contra Sabre (SSO + purchase), incluyendo el flujo de check-in web (WCI) y las
compras **Buy Now Pay Later (BNPL)** con su captura posterior. Es el paso que
convierte un pago aprobado en un ticket emitido en el GDS.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: el flujo de pago del wallet tras aprobar el pago (HTTP `sabre/purchase*`)
- **Llamo a**: Sabre (SSO `sso.client`, purchase `purchase.client`/`purchase-wci.client`, BNPL `bnpl.client`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colección `custom_trace_http` (trazas)
- Mensajería: `@golevelup/nestjs-rabbitmq`
- Integración: Sabre (SSO + purchase, XML)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `create-purchase` | `POST sabre/purchase` | Compra/emisión estándar en Sabre |
| `create-purchase-wci` | `POST sabre/purchase/wci` | Compra en flujo de check-in web |
| `create-bnpl-purchase` | `POST sabre/purchase/bnpl` | Compra Buy Now Pay Later |
| (captura BNPL) | `POST sabre/purchase/bnpl/capture` | Captura del pago diferido |
| `init-sso` | interno | Inicializa SSO con Sabre |
| `create-custom-trace-http` | interno | Traza HTTP para debugging |

---

## HTTP API

**Base path**: `/sabre`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/sabre/purchase` | Compra estándar |
| `POST` | `/sabre/purchase/wci` | Compra en check-in web |
| `POST` | `/sabre/purchase/bnpl` · `/bnpl/capture` | Compra BNPL + captura |

---

## Base de datos MongoDB

Colección `custom_trace_http` — trazas de las llamadas a Sabre (debugging/auditoría).

---

## Flujo principal

```mermaid
sequenceDiagram
    participant PAY as Pago aprobado (wallet)
    participant SP as sky-purchase-sabre-ms
    participant SAB as Sabre (SSO + purchase)

    PAY->>SP: POST /sabre/purchase (pago aprobado)
    SP->>SAB: init SSO
    SP->>SAB: purchase (emite ticket)
    SAB-->>SP: confirmación
    Note over SP: BNPL → compra ahora, captura del pago después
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

- Es el **puente pago → emisión**: cierra la compra emitiendo en Sabre. Ver [flujo-pago-wallet.md](../../../../flujos/flujo-pago-wallet.md) y [flujo-compra.md](../../../../flujos/flujo-compra.md).
- Soporta **BNPL** (Buy Now Pay Later) con captura diferida.

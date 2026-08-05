# sky-loyalty-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio del **programa de fidelización SKY+**. Es la fuente de verdad de los
socios loyalty: crea/consulta/actualiza miembros, su nivel (tier), balances de
puntos, wallet de puntos y el ledger de transacciones. Provee el FFN y los datos de
socio que el resto del ecosistema consume (alta de cuenta, pago con puntos).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `account-external-registration-bl` (alta socio), `wallet-loyalty-payment-management-ms` (pago con puntos), portal/app (HTTP `v1/members`)
- **Llamo a**: `person-key` (person-key.client), `qurable-loyalty` (motor de puntos)
- Ver [flujo-autenticacion.md](../../../../flujos/flujo-autenticacion.md)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose)
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases (15 interactors)

| Interactor | Descripción |
|-----------|-------------|
| `create-member` / `find-member` / `find-member-by-email` / `delete-member` / `restore-member` / `find-deleted-member` | CRUD de socios |
| `find-member-level` | Nivel/tier del socio |
| `find-member-balances` / `find-member-wallet` | Balances y wallet de puntos |
| `get-ledger-transactions` | Historial de movimientos de puntos |
| `find-ffn-by-email` | FFN por email |
| `update-member-loyaltyid` | Actualiza el loyalty id |

---

## HTTP API

**Base path**: `/v1/members`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/members` | Crear socio |
| `GET`  | `/v1/members` · `/internal` · `/internal/by-loyalty-id` | Consultar socios |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| `person-key` | `person-key.client` | Identificador de persona |
| `qurable-loyalty` | `qurable-loyalty.client` | Motor de puntos/loyalty |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant EXT as account-external-registration-bl
    participant LYT as sky-loyalty-ms
    participant Q as qurable-loyalty

    EXT->>LYT: POST /v1/members (alta socio)
    LYT->>Q: crea el socio en el motor de puntos
    Q-->>LYT: FFN + balances
    Note over LYT: pago con puntos → wallet-loyalty-payment-management-ms consulta balances aquí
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

- Es el **backend del programa SKY+**: FFN, tier, puntos y ledger. Consumido por el alta de cuenta ([flujo-autenticacion.md](../../../../flujos/flujo-autenticacion.md)) y el pago con puntos ([flujo-pago-wallet.md](../../../../flujos/flujo-pago-wallet.md)).

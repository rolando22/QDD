# wallet-sernac-ms
> Versión: 2.1.0 | Última actualización: 07-07-2026

Microservicio de **datos SERNAC** — la carga y gestión de las devoluciones
reguladas por SERNAC (Servicio Nacional del Consumidor de Chile). Almacena los
usuarios/afectados que deben ser compensados según resoluciones SERNAC, sus
cuentas bancarias, tipos de cambio, y expone la información para ejecutar y
consultar esas devoluciones (por documento/RUT). Es el registro de verdad de los
casos SERNAC dentro del wallet.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: backoffice SERNAC (`wallet-users-sernac-module`), `wallet-refund-bl`, `wallet-skycash-ms`, `travel-bank-account-management-ms`
- **Llamo a**: `wallet-crud-ms`, `wallet-skycash-ms`
- **Auth interna**: Microsoft (login.microsoftonline.com)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — DB `wallet-sernac-qa`
- Auth: `@skyairline/lib-auth`, `@nestjs/jwt` (+ Microsoft Entra)
- Puerto contenedor: 3000

---

## Use Cases (16 interactors — agrupados)

| Grupo | Interactors |
|-------|-------------|
| Carga de datos | `upload-sernac-data`, `upload-sernac-data-v2`, `upload-exchange-rate-data` |
| Consulta | `find-sernac-data`, `find-sernac-users`, `group-user-sernac-data-by-rut`, `retrieve-sernac-refunds`, `find-all-account-types`, `find-all-banks` |
| Compensación / redención | `attach-sernac-cash`, `attach-sernac-cash-v2`, `update-redeem`, `update-redeem-v2`, `refund-user-sernac` |
| Cuentas / login | `create-bank-account`, `create-login-failed-user` |

---

## HTTP API

| Base path | Endpoints |
|-----------|-----------|
| `/data-sernac` | `POST find`, `POST query`, `POST all`, `GET refund/:documentNumber`, `GET group-order/:rut` |
| `/upload-data` | `POST /`, `POST v2` |
| `/banks` | catálogo de bancos |

---

## Base de datos MongoDB

DB QA: `wallet-sernac-qa`

| Colección | Contenido |
|-----------|-----------|
| `UsersSernac` | Usuarios/afectados SERNAC |
| `refunds` | Devoluciones SERNAC |
| `BankAccounts` / `Banks` | Cuentas y catálogo de bancos |
| `AccountTypes` | Tipos de cuenta |
| `ExchangeRate` | Tipos de cambio |
| `Users` / `LoginFailedUsers` | Usuarios / intentos fallidos |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant BO as Backoffice SERNAC
    participant SE as wallet-sernac-ms
    participant DB as MongoDB (wallet-sernac-qa)
    participant RF as wallet-refund-bl

    BO->>SE: POST /upload-data (carga afectados SERNAC)
    SE->>DB: guarda UsersSernac + ExchangeRate
    BO->>SE: GET /data-sernac/refund/:documentNumber
    SE->>DB: consulta refunds del afectado
    RF->>SE: refund-user-sernac (ejecuta compensación)
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-sernac-ms.yml`

---

## Notas especiales

- **Cumplimiento regulatorio (SERNAC/Chile)**: gestiona compensaciones obligatorias a consumidores. Consultable por RUT/documento.
- El backoffice asociado es `wallet-users-sernac-module` (módulo publish).

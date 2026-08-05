# wallet-banco-chile-ms
> Versión: 1.2.0 | Última actualización: 07-07-2026

Microservicio de **integración con Banco de Chile** para pagos del wallet.
Crea órdenes de pago contra el banco, las liquida (settle) y consulta su estado.
Aísla al ecosistema de wallet de los detalles del API de Banco de Chile.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: flujo de wallet/checkout (HTTP `banco-chile/*`)
- **Llamo a**: Banco de Chile (HTTP, vía `banco-chile.client`)
- **Server QA**: `https://wallet-banco-chile-ms-qa.skyairline.com/`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) configurado (uso marginal)
- Auth: `@skyairline/lib-auth`, `@nestjs/jwt`
- HTTP client: `@nestjs/axios`
- Puerto contenedor: 3000

> El `package.json` conserva el nombre de plantilla `ms-arquitecturabase-nestjs`.

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `CreateOrderInteractor` | `POST banco-chile/create/order` | Crea la orden de pago en Banco de Chile |
| `SettleOrderInteractor` | `POST banco-chile/settle/order` | Liquida/confirma la orden |
| `GetStatusBancoChileInteractor` | `POST banco-chile/status` | Consulta el estado de la orden |

---

## HTTP API

**Base path**: `/banco-chile`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/banco-chile/create/order` | Crear orden de pago |
| `POST` | `/banco-chile/settle/order` | Liquidar orden |
| `POST` | `/banco-chile/status` | Estado de la orden |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Cuándo lo llama |
|----------|---------|-----------------|
| Banco de Chile | `banco-chile.client.ts` | Crear/liquidar/consultar órdenes de pago |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant WAL as Wallet / checkout
    participant BC as wallet-banco-chile-ms
    participant BANK as Banco de Chile

    WAL->>BC: POST /banco-chile/create/order
    BC->>BANK: crea orden de pago
    BANK-->>BC: id/estado
    WAL->>BC: POST /banco-chile/settle/order
    BC->>BANK: liquida
    WAL->>BC: POST /banco-chile/status
    BC->>BANK: consulta estado
    BC-->>WAL: estado del pago
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-banco-chile-ms.yml`

---

## Problemas detectados

| Prioridad | Problema | Ubicación | Sugerencia |
|-----------|----------|-----------|------------|
| Baja | Nombre del paquete quedó como plantilla `ms-arquitecturabase-nestjs` | `package.json` | Renombrar a `wallet-banco-chile-ms` |

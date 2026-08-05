# wallet-credit-line-ms
> Versión: 1.0.0 | Última actualización: 07-07-2026

Microservicio de **línea de crédito del wallet**. Gestiona el cupo/línea de crédito
del usuario (por ejemplo, para pago diferido o compras corporativas), recalculando
el crédito disponible tras consumos y pagos. Es la capa de datos/lógica de la línea
de crédito.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `wallet-credit-line-bff` (fachada) y flujos que consumen/actualizan crédito (HTTP `credit-line/*`)
- **Persisto**: la línea de crédito en MongoDB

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
| `recalculate-availabe` (sic) | `PUT credit-line/recalculate-available` | Recalcula el crédito disponible del usuario |

---

## HTTP API

**Base path**: `/credit-line`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `PUT`  | `/credit-line/recalculate-available` | Recalcular crédito disponible |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant BFF as wallet-credit-line-bff / consumo
    participant CL as wallet-credit-line-ms
    participant DB as MongoDB

    BFF->>CL: PUT /credit-line/recalculate-available (tras consumo/pago)
    CL->>DB: recalcula y persiste el disponible
    CL-->>BFF: crédito actualizado
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-credit-line-ms.yml`

---

## Notas especiales

- Capa **MS** del par con `wallet-credit-line-bff` (fachada). Relacionado con `wallet-credit-line-bl` / `business-credit-line` (línea de crédito corporativa).
- Typo en el nombre del interactor: `recalculate-availabe` (falta la "l").

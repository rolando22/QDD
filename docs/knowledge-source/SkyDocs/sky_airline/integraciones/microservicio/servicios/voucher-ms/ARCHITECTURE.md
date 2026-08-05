# voucher-ms
> Versión: 1.0.0 | Última actualización: 07-07-2026

Microservicio de **recuperación de vouchers**. Su función es obtener la
información de un voucher de viaje (retrieve) y su detalle, sirviendo de fuente de
datos para la capa de negocio (`voucher-bl`) y otros consumidores. Es la puerta de
lectura de vouchers.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: `voucher-bl` y flujos que necesitan datos del voucher (HTTP `voucher/retrieve`)
- **Llamo a**: proveedor/origen de vouchers (`retrieve-voucher.client`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) configurado
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `retrieve-voucher` | `POST voucher/retrieve` | Recupera el voucher |
| `retrieve-voucher-details` | `POST voucher/v2/retrieve` | Recupera el voucher con detalle (v2) |

---

## HTTP API

**Base path**: `/voucher`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/voucher/retrieve` | Recuperar voucher |
| `POST` | `/voucher/v2/retrieve` | Recuperar con detalle (v2) |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| Proveedor de vouchers | `retrieve-voucher.client` | Recuperación del voucher |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant VB as voucher-bl
    participant VM as voucher-ms
    participant SRC as Origen de vouchers

    VB->>VM: POST /voucher/retrieve
    VM->>SRC: recupera el voucher
    SRC-->>VM: datos del voucher
    VM-->>VB: voucher (+ detalle en v2)
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/voucher-ms.yml`

---

## Notas especiales

- Es la capa **MS** del par con `voucher-bl` (negocio). Existe además `voucher_ms` (con guion bajo, en `shared/`) — implementación Express separada.

# wallet-credit-line-bff
> Versión: 1.0.0 | Última actualización: 07-07-2026

**BFF de la línea de crédito.** Es la fachada que exponen los frontends para operar
la línea de crédito del wallet: recibe las solicitudes de actualización y las
delega en el microservicio de línea de crédito. Simplifica y unifica el acceso a la
línea de crédito para los clientes.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: frontends/flujos que operan la línea de crédito (HTTP `credit-line`)
- **Llamo a**: `wallet-credit-line-ms` (vía `credit-line-microservice.gateway`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Auth: `@skyairline/lib-auth`
- HTTP client: axios (gateway)
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `update-credit-line` | `PUT /credit-line` | Actualiza la línea de crédito (delega en el MS) |

---

## HTTP API

**Base path**: `/credit-line`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `PUT`  | `/credit-line` | Actualizar la línea de crédito |

---

## Dependencias externas (HTTP)

| Servicio | Gateway | Uso |
|----------|---------|-----|
| `wallet-credit-line-ms` | `credit-line-microservice.gateway` | Recalcular/actualizar el crédito |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant FE as Frontend / flujo
    participant BFF as wallet-credit-line-bff
    participant CL as wallet-credit-line-ms

    FE->>BFF: PUT /credit-line
    BFF->>CL: recalculate-available
    CL-->>BFF: crédito actualizado
    BFF-->>FE: respuesta unificada
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-credit-line-bff.yml`

---

## Notas especiales

- **BFF fino**: fachada de `wallet-credit-line-ms`. Vive en `shared` porque lo consumen distintos canales (retail/corporativo).

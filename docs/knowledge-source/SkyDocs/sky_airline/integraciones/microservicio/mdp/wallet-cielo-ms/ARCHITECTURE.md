# wallet-cielo-ms
> Versión: 1.0.0 | Última actualización: 07-07-2026

Microservicio de **integración con Cielo** (adquirente de tarjetas líder de Brasil).
Obtiene el token de acceso, valida cuotas (installments), crea la orden de pago y
consulta su estado contra el API de Cielo. Aísla al wallet de esta pasarela local
brasileña.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: checkout/wallet (HTTP `cielo/*`), `wallet-monitor-bl` (health)
- **Llamo a**: Cielo (`cielo.client`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) configurado
- Auth: `@skyairline/lib-auth`, `@nestjs/jwt`
- Puerto contenedor: 3000

> El `package.json` conserva el nombre de plantilla `ms-arquitecturabase-nestjs`.

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `get-access-token` | `POST cielo/access/token` | Token de acceso a Cielo |
| `validate-installments` | `POST cielo/validate/installments` | Valida cuotas disponibles |
| `send-payment` | `POST cielo/create/order` | Crea la orden de pago |
| `get-status` | `POST cielo/status` | Estado de la orden |

---

## HTTP API

**Base path**: `/cielo`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/cielo/access/token` | Token de acceso |
| `POST` | `/cielo/validate/installments` | Validar cuotas |
| `POST` | `/cielo/create/order` | Crear orden |
| `POST` | `/cielo/status` | Estado |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| Cielo | `cielo.client` | Token, cuotas, orden, estado |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CO as Checkout / wallet (Brasil)
    participant CI as wallet-cielo-ms
    participant C as Cielo

    CO->>CI: POST /cielo/access/token
    CO->>CI: POST /cielo/validate/installments
    CO->>CI: POST /cielo/create/order
    CI->>C: procesa el pago
    CI-->>CO: estado
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-cielo-ms.yml`

---

## Notas especiales

- Pasarela **local de Brasil** con soporte de **cuotas** (installments), característica clave del mercado brasileño. Complementa a `wallet-rede-ms`.

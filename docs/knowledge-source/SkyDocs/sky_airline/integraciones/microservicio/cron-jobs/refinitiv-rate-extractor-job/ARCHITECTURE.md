# refinitiv-rate-extractor-job
> Versión: (job) | Última actualización: 07-07-2026

**Job extractor de tipos de cambio desde Refinitiv.** Cron que consulta las tasas de
cambio de divisas en Refinitiv (proveedor de datos financieros, ex-Thomson Reuters) y
las publica/actualiza para que el wallet y la venta tengan tipos de cambio al día.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Corre como job** (cron)
- **Llamo a**: Refinitiv (`currency-exchange-rates.client`)
- **Publico** (RabbitMQ): instrumentos capturados (`instruments-captured.emiter`)

---

## Stack

- Runtime: Node.js + NestJS + cron · MongoDB (Mongoose) · Mensajería RabbitMQ · Puerto 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `get-refinitiv-exchange-rates` | Extrae las tasas de cambio de Refinitiv y las publica |

---

## Dependencias externas

| Servicio | Uso |
|----------|-----|
| Refinitiv | Tasas de cambio de divisas |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CRON as Scheduler
    participant FX as refinitiv-rate-extractor-job
    participant REF as Refinitiv
    participant BUS as RabbitMQ

    CRON->>FX: get-refinitiv-exchange-rates
    FX->>REF: consulta tasas de cambio
    FX->>BUS: publica instrumentos capturados
```

---

## Setup local

```bash
npm install && npm run start:dev
```

---

## Notas especiales

- Fuente de **tipos de cambio** del wallet (alimenta `wallet-exchange-ms` / `sky-ms-crud-wallet.rate`). Refinitiv = datos financieros (ex-Thomson Reuters).

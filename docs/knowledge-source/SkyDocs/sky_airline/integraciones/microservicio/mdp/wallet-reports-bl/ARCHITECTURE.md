# wallet-reports-bl
> Versión: 1.4.0 | Última actualización: 07-07-2026

Capa de negocio de **reportes del wallet**. Genera y sube a AWS S3 los reportes
de la operación del wallet (pagos, gift cards, vouchers y sus estados/vencimientos)
a partir de la carga de archivos Excel y de eventos de creación masiva de vouchers.
Es el servicio que produce los archivos de reporte que consume el backoffice.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: backoffice de wallet (HTTP `reports/*`)
- **Upstream mío** (RabbitMQ): `giftcard-giftcardCreated` / `REPORTS-BULK-VOUCHERS` (creación masiva de vouchers → genera reporte)
- **Llamo a**: AWS S3 (almacenamiento de reportes), `notification-ms`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) — colecciones `Payment`, `Payment_method`, `Query_report`
- Mensajería: `@golevelup/nestjs-rabbitmq` (consumer)
- Almacenamiento: AWS S3
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `upload-excel-files-to-aws` | Sube reportes Excel a S3 |
| `upload-giftcard-report-to-aws` | Reporte de gift cards |
| `upload-voucher-report-to-aws` | Reporte de vouchers |
| `upload-voucher-status-report-to-aws` | Reporte de estados de voucher |
| `upload-voucher-due-date-report-to-aws` | Reporte de vencimientos de voucher |

---

## HTTP API

**Base path**: `/reports`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/reports/upload-excel-files` | Subir archivos Excel de reporte |
| `POST` | `/reports/upload-giftcard-reports` | Subir reportes de gift cards |

---

## RabbitMQ (Consume)

| Queue | Exchange | Routing Key | Handler |
|-------|----------|-------------|---------|
| `wallet-reports` | `giftcard-giftcardCreated` | `REPORTS-BULK-VOUCHERS` | `wallet-bulk-vouchers.message` — genera reporte de creación masiva |

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `Payment` | Pagos (para reportes) |
| `Payment_method` | Métodos de pago |
| `Query_report` | Definiciones/consultas de reporte |

---

## Dependencias externas

| Servicio | Uso |
|----------|-----|
| AWS S3 | Almacenamiento de reportes (`aws-s3.client`) |
| `notification-ms` | Notificación (reporte listo) |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant BUS as RabbitMQ (giftcard-giftcardCreated)
    participant WR as wallet-reports-bl
    participant S3 as AWS S3
    participant BO as Backoffice

    BUS->>WR: REPORTS-BULK-VOUCHERS (creación masiva)
    WR->>WR: arma el reporte (vouchers/estados/vencimientos)
    WR->>S3: sube el archivo
    BO->>WR: POST /reports/upload-excel-files (carga manual)
    WR->>S3: sube
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/wallet-reports-bl.yml`

---

## Notas especiales

- Consumidor de eventos de `wallet-giftcard-ms` (creación masiva de vouchers) para generar reportes automáticamente.
- Frontend asociado de visualización: `app-skyin-wallet-report`.

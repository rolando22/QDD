# sky-bank-payroll-generation-bl
> Versión: 1.6.0 | Última actualización: 07-07-2026

Servicio de **generación de nóminas bancarias (payroll) para devoluciones**.
Toma los pagos de devolución pendientes y genera los archivos de nómina de
transferencia por banco/país (Chile, Perú, Bank of America), gestiona la
conciliación de esos pagos (individual y masiva) y actualiza el estado de las
devoluciones y los movimientos de wallet. Es el puente entre el motor de
devoluciones y la ejecución bancaria real.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: backoffice de devoluciones / jobs (HTTP `generate`, `conciliation`)
- **Llamo a**: `payout-refund-ms`, `payout-management-publisher-ms`, `sky-ms-crud-wallet`, `refund-payment-bl`
- **Almacenamiento**: GCS (`bucket_name: static.wallet`) para los archivos de nómina
- **Auth interna**: Microsoft (login.microsoftonline.com — validación de tokens)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Auth: `@skyairline/lib-auth`, `@nestjs/jwt` (+ Microsoft Entra para validación)
- Almacenamiento: Google Cloud Storage (`static.wallet`)
- Puerto contenedor: 3000

---

## Use Cases (12 interactors)

| Interactor | Descripción |
|-----------|-------------|
| `generate-payroll` | Genera nómina (genérica) |
| `generate-payroll-peru` / `generate-payroll-bofa` | Nómina por país/banco (Perú / Bank of America) |
| `payroll-conciliation` / `payroll-conciliations` | Conciliación (individual / masiva) |
| `get-paginated-payrolls` | Consulta de nóminas |
| `upload-file` | Carga de archivo (conciliación) |
| `update-refunds-status` | Actualiza estado de devoluciones |
| `refund-travel-bank` | Devolución a Travel Bank |
| `update-wallet-movements` | Actualiza movimientos de wallet |
| `payroll-confirmation-email` / `payment-notification-email` | Notificaciones por email |

---

## HTTP API

**Base path**: `/`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/` | Listar nóminas (paginado) |
| `POST` | `/generate` | Generar nómina bancaria |
| `POST` | `/conciliation` · `/bulk-conciliation` | Conciliar pagos (individual / masivo) |

---

## Dependencias externas (HTTP / almacenamiento)

| Servicio | URL en QA | Uso |
|----------|-----------|-----|
| `payout-refund-ms` | `http://payout-refund-ms-auto-deploy...:3000` | Pagos de devolución a nómina |
| `payout-management-publisher-ms` | `http://payout-managment-publisher-ms-auto-deploy...:3000` | Publicación de eventos |
| `sky-ms-crud-wallet` | `http://sky-ms-crud-wallet-auto-deploy...:5090` | Movimientos de wallet |
| `refund-payment-bl` | `http://refund-payment-bl-auto-deploy...:3000` | Pago de devolución |
| GCS | bucket `static.wallet` | Archivos de nómina |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant BO as Backoffice devoluciones
    participant PG as sky-bank-payroll-generation-bl
    participant MS as payout-refund-ms
    participant GCS as GCS (static.wallet)

    BO->>PG: POST /generate (país/banco)
    PG->>MS: find-payments-to-payroll
    PG->>PG: genera archivo de nómina (CL/PE/BofA)
    PG->>GCS: sube el archivo
    BO->>PG: POST /conciliation (carga respuesta banco)
    PG->>MS: update-refunds-status + wallet movements
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/sky-bank-payroll-generation-bl.yml`

---

## Notas especiales

- Cierra el ciclo de devoluciones: `payout-refund-bl`/`-ms` deciden el pago → este servicio genera la **transferencia bancaria real** y concilia la respuesta del banco.
- Soporta múltiples formatos de nómina por país/banco (Chile, Perú, Bank of America).

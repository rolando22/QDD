# acepta-integration-ms
> Versión: 1.0.0 (NestJS, base ms-arquitecturabase-nestjs) | Última actualización: 14-07-2026

Microservicio de **integración con Acepta** para la emisión de **Documentos Tributarios Electrónicos (DTE)** chilenos ante el SII. Recibe las solicitudes de emisión desde el ecosistema de pagos/facturación y genera con Acepta: **boletas**, **facturas**, **notas de crédito** y **notas de débito**, persistiendo el resultado. Es el puente único de Sky hacia el proveedor certificado Acepta.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Usado por (HTTP)**: servicios de facturación/pagos que necesitan emitir un DTE tras una compra/reembolso.
- **Yo llamo (HTTP)**: **Acepta** (proveedor DTE/SII) vía `microservice-client/http/sendRequest/request.client.ts`.
- **Mensajería**: `@golevelup/nestjs-rabbitmq` (integración con el ecosistema de eventos).
- **Base de datos**: MongoDB — colección `dte`.

---

---

## Stack

- Runtime: **Node.js + NestJS 7** (Clean Architecture, `src/microservice/{application-core, infraestructure, user-interface}`; base `ms-arquitecturabase-nestjs`)
- Mensajería: `@golevelup/nestjs-rabbitmq`
- Base de datos: **MongoDB** (Mongoose 5)
- HTTP: Axios → Acepta

---

## HTTP API

**Base**: `dte`

| Método | Endpoint | Caso de uso | Documento |
|--------|----------|-------------|-----------|
| `POST` | `dte/receipt/create` | `receiptCase` | Boleta electrónica |
| `POST` | `dte/invoice/create` | `invoiceCase` | Factura electrónica |
| `POST` | `dte/debitnote/create` | `debitNoteCase` | Nota de débito |
| `POST` | `dte/creditnote/create` | `creditNoteCase` | Nota de crédito |

Todos convergen en `createDte.interactor` que arma el payload y llama a Acepta.

---

## Casos de uso (interactors)

| Interactor | Descripción |
|-----------|-------------|
| `createDte` | Orquestador común de emisión de DTE |
| `receiptCase` / `invoiceCase` / `debitNoteCase` / `creditNoteCase` | Especialización por tipo de documento |

---

## Base de datos MongoDB

| Colección | Contenido |
|-----------|-----------|
| `dte` | Documentos tributarios emitidos (tipo, folio, estado, respuesta de Acepta) |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant FAC as Facturación/Pagos
    participant MS as acepta-integration-ms
    participant AC as Acepta (SII)
    participant DB as MongoDB

    FAC->>MS: POST dte/invoice/create (datos de la venta)
    MS->>MS: createDte + invoiceCase (arma DTE)
    MS->>AC: Emite DTE (HTTP)
    AC-->>MS: Folio + estado / timbre
    MS->>DB: Guarda dte
    MS-->>FAC: Resultado de la emisión
```

---

## Notas especiales

- **Único puente a Acepta**: cambios en la API de Acepta impactan toda la facturación electrónica chilena de Sky.
- **NestJS 7** sobre la base `ms-arquitecturabase-nestjs` (el `name` del paquete sigue siendo el de la plantilla).
- Cumplimiento tributario (SII): la persistencia en `dte` es la traza fiscal.

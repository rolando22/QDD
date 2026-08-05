# bo-sky-financialgateway
> Versión: 0.0.1 (Express, Node 8) | Última actualización: 14-07-2026

Gateway de **integración financiera y tributaria** de Sky (`SkyAirline Web Service Gateway`). Es la fachada única entre el backoffice/finanzas y los sistemas externos financieros: el **ERP (Oracle EBS: órdenes de compra PO, recepción GR, jobs ESS, reportes, memo lines, clientes, proveedores, bancos, movimientos)**, los **proveedores de facturación electrónica por país** (Acepta Chile/Perú, Tralix México), tipos de cambio (**OANDA**) y servicios de numeración/corporativos. Registra movimientos internos/externos y consulta el estado de las operaciones financieras.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Usado por (HTTP)**: portales/backoffice de finanzas y jobs financieros (`financial-cron-jobs`, `corp-payments-conciliations-bl`).
- **Yo llamo**:
  - **ERP** (`ERP_URL_PREFIX`, `ICS_URL_PREFIX`) — Oracle EBS financials (PO/GR/ESS/reportes)
  - **Acepta** Chile/Perú (`aceptaChile.js`, `aceptaPeru.js`) y **Tralix** México (`tralixMexico.js`, `SKY_TRALIX_URL/_SFTP_URL`) — DTE/facturación electrónica
  - **OANDA** (`OANDA_API_URL`) — tipos de cambio
  - `CORP_URL`, `DATASCOPE_API_URL`, numbering services (MX/general)
- **Base de datos**: MongoDB (`MONGODB_URL`).

---

---

## Stack

- Runtime: **Node.js 8.9 + Express 4** (⚠️ runtime EOL)
- Base de datos: **MongoDB**
- Integraciones: Oracle EBS (ERP), Acepta (CL/PE), Tralix (MX), OANDA; parseo XML (express-xml-bodyparser)
- Docs: Swagger (`api-docs/`)

---

## HTTP API (principales, base `/financial`)

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/financial/registerPO` · `/registerGR` | Registrar orden de compra / recepción (ERP) |
| `POST` | `/financial/registerInternalMovements` · `/registerExternalMovements` | Registrar movimientos financieros |
| `POST` | `/financial/runReport` · `getESSJobStatus` | Ejecutar reporte / estado de job ESS (Oracle) |
| `GET` | `/financial/getPOStatus` · `getPOApprovedItems` · `getPOProcessedStatus` | Estado de órdenes de compra |
| `GET/POST` | `/financial/getCustomers` · `findCustomer` · `findSupplier` · `getBuyers` | Maestros ERP (clientes, proveedores, compradores) |
| `GET` | `/financial/getBanks` · `getMemoLines` | Bancos / memo lines |
| `GET` | `/health` · `/ready` · `/api-docs.json` | Health / Swagger |

---

## Módulos financieros (`financial/`)

`erp.js` (Oracle EBS), `aceptaChile.js` · `aceptaPeru.js` · `tralixMexico.js` · `dte.js` (facturación electrónica), `oandaService.js` · `exchangeService.js` (tipos de cambio), `banksService.js`, `corpService.js`, `fahService.js`, `aprobacionAutomatica.js` (reglas de aprobación), `businessRules.js`.

---

## Flujo principal (registrar PO en ERP)

```mermaid
sequenceDiagram
    participant FIN as Backoffice finanzas
    participant GW as bo-sky-financialgateway
    participant ERP as ERP (Oracle EBS)

    FIN->>GW: POST /financial/registerPO
    GW->>GW: businessRules + aprobacionAutomatica
    GW->>ERP: Registra PO (ERP_URL)
    ERP-->>GW: Estado / número
    GW-->>FIN: Resultado
```

---

## Notas especiales

- **Node 8.9 (EOL)**: runtime muy antiguo; alto riesgo de seguridad/soporte. Prioridad de modernización.
- **Multi-país tributario**: DTE distinto por país (Acepta CL/PE vs Tralix MX) — la lógica fiscal está acoplada aquí; solapa con `acepta-integration-ms`.
- **Fachada crítica al ERP**: única puerta a Oracle EBS para PO/GR/movimientos. `index.js` es monolítico (~1700 líneas).

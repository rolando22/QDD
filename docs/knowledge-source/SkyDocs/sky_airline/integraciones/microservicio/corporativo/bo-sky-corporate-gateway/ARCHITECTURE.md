# bo-sky-corporate-gateway
> Versión: 4.7.0 | Última actualización: 14-07-2026

Gateway/BFF del **canal corporativo B2B** de Sky (`SKY Airline - Corporate Gateway API`). Es la fachada única sobre la que se apoyan los backoffices y portales corporativos (empresas, mercado público, PerúCompras): centraliza empresas, sucursales, usuarios y ejecutivos de negocio, reservas (individuales y grupales), órdenes, movimientos de compra, **líneas de crédito** con auditoría, promociones B2B, documentos de pago, reportes y notificaciones. Orquesta ~13 microservicios corporativos por HTTP y publica/consume eventos de booking por RabbitMQ.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Usado por (HTTP)**: `portal-backoffice-perucompras`, backoffices/portales corporativos y de mercado público (canal B2B).
- **Yo llamo (HTTP)** — vía `configuration/index.js`:
  - `booking-ms` (`BOOKING_MS_URL`), `business-ms` (`BUSINESS_MS_URL`)
  - `corporate-publisher-ms` (`CORPORATE_PUBLISHER_MS_URL`), `corporate-promotion-bl` (`CORPORATE_PROMOTION_BL_URL`)
  - `corporate-report` (`CORPORATE_REPORT_URL`), `corporate-audit-ms` (`CORPORATE_AUDIT_MS_URL`)
  - `sky-notification-ms` (`SKY_NOTIFICATION_MS_URL`), `auth-service` (`AUTH_SERVICE_URL`), `auth-cloud` (`AUTH_CLOUD_URL`)
  - `apisperu` (`APISPERU_URL`), `sky-ods` (`SKY_ODS_URL`), `mp-xml` (`MP_XML_URL` — mercado público XML), Firebase (`FIREBASE_DATABASE_URL`)
- **RabbitMQ**: publica a exchange configurado; consumidores con **DLX `booking-return-booking`**.
- **Base de datos**: MongoDB propio (`MONGO_URL`) para auditoría de crédito, movimientos, órdenes, empresas, etc.

---

---

## Stack

- Runtime: **Node.js + Express 4** (`server.js` → `routes/ExpressApp.js`), logging `bunyan`
- Base de datos: **MongoDB** (Mongoose 5, `MONGO_URL`)
- Mensajería: **amqplib** (`mq/amqp-client.js`, `mq/mq-conex.js`) — exchanges + DLX `booking-return-booking`
- HTTP client: Axios hacia microservicios corporativos
- Auth: `auth-service` / `auth-cloud`
- Validación: express-validator; parseo XML (express-xml-bodyparser) para mercado público
- Docs: Swagger (`api-docs/`, `/api-docs.json`)

---

## HTTP API (controllers)

20 controllers Express montados en `/`:

| Controller | Dominio |
|-----------|---------|
| `EmpresaController`, `SucursalController`, `BusinessExecutiveController`, `BusinessClusterModel` | Empresas, sucursales, ejecutivos de negocio |
| `UserController`, `UserNotificationController`, `NotificationsController` | Usuarios y notificaciones |
| `ReservaController`, `ReservaGrupalController`, `OrderController` | Reservas (individual/grupal) y órdenes |
| `MovementPurchaseController` / `MovimientoCompraController` | Movimientos de compra |
| `CreditController` | Líneas de crédito (+ auditoría e historial) |
| `PromotionController`, `BusinessPromotionController` | Promociones B2B |
| `DocumentoController`, `PaymentDocumentController` | Documentos y documentos de pago |
| `MercadoPublicoController` | Mercado público (XML) |
| `FrequentPassengerController` | Pasajero frecuente |
| `ReportController` | Reportes |
| `WalletAuditController` | Auditoría de wallet |
| `AdminController` | Administración |

---

## RabbitMQ

- Cliente propio `mq/amqp-client.js` (`assertExchange`/`assertQueue`/`publish`/`consume`) y `mq/mq-conex.js` (`postToExchange`).
- **DLX**: colas declaradas con `deadLetterExchange: 'booking-return-booking'` → los mensajes fallidos de booking se redirigen a ese exchange.
- `CorporatePublisherService` publica eventos corporativos (se apoya además en `corporate-publisher-ms`).

> Los nombres de exchange/routing key se resuelven por config (`config/`, `configuration/`). Revisar `configuration-qa-k8s` para valores reales.

---

## Base de datos MongoDB (modelos)

23 modelos Mongoose. Principales:

| Colección (modelo) | Contenido |
|--------------------|-----------|
| `BusinessModel`, `BranchOfficeModel`, `BusinessClusterModel`, `BusinessExecutiveModel` | Empresas, sucursales, clusters, ejecutivos |
| `UserModel`, `MigrationUserModel` | Usuarios corporativos |
| `BookingModel`, `GroupBookingModel`, `OrderModel` | Reservas y órdenes |
| `CreditModel`, `CreditLineAuditModel`, `CreditLineHistoryModel`, `CreditLineAudit/*` | Crédito + auditoría/historial |
| `PurchaseMovementModel`, `MovementAuditModel` | Movimientos de compra + auditoría |
| `PromotionModel`, `BusinessPromotionModel` | Promociones |
| `DocumentModel`, `PaymentDocumentModel` | Documentos / documentos de pago |
| `PublicMarketAudit`, `FrequentPassengerModel`, `ReportModel`, `ConfigModel`, `ServicesPermisions` | Mercado público, PF, reportes, config, permisos |

---

## Dependencias externas (HTTP)

| Servicio | Config key (env) | Cuándo se llama |
|----------|------------------|-----------------|
| `booking-ms` | `BOOKING_MS_URL` | Reservas/booking |
| `business-ms` | `BUSINESS_MS_URL` | Datos de empresas/usuarios |
| `corporate-publisher-ms` | `CORPORATE_PUBLISHER_MS_URL` | Publicación de eventos corporativos |
| `corporate-promotion-bl` | `CORPORATE_PROMOTION_BL_URL` | Promociones |
| `corporate-report` | `CORPORATE_REPORT_URL` | Reportes |
| `corporate-audit-ms` | `CORPORATE_AUDIT_MS_URL` | Auditoría |
| `sky-notification-ms` | `SKY_NOTIFICATION_MS_URL` | Notificaciones |
| `auth-service` / `auth-cloud` | `AUTH_SERVICE_URL` / `AUTH_CLOUD_URL` | Autenticación |
| `apisperu` | `APISPERU_URL` | Integración Perú |
| `sky-ods` | `SKY_ODS_URL` | ODS operacional |
| `mp-xml` | `MP_XML_URL` | Mercado público (XML) |
| Firebase | `FIREBASE_DATABASE_URL` | Realtime / notificaciones |

---

## Variables de entorno (relevantes)

```
MONGO_URL
BOOKING_MS_URL, BUSINESS_MS_URL, CORPORATE_PUBLISHER_MS_URL, CORPORATE_PROMOTION_BL_URL
CORPORATE_REPORT_URL, CORPORATE_AUDIT_MS_URL, SKY_NOTIFICATION_MS_URL
AUTH_SERVICE_URL, AUTH_CLOUD_URL, APISPERU_URL, SKY_ODS_URL, MP_XML_URL
FIREBASE_DATABASE_URL
```

---

## Flujo principal (reserva corporativa con crédito)

```mermaid
sequenceDiagram
    participant BO as Backoffice/Portal corporativo
    participant GW as bo-sky-corporate-gateway
    participant BK as booking-ms
    participant CR as (crédito, Mongo)
    participant PUB as corporate-publisher-ms
    participant NT as sky-notification-ms

    BO->>GW: POST reserva corporativa
    GW->>CR: Valida/afecta línea de crédito (Mongo + auditoría)
    GW->>BK: Crea booking (HTTP)
    GW->>PUB: Publica evento corporativo (RabbitMQ)
    Note over GW: fallos de booking → DLX booking-return-booking
    GW->>NT: Notifica al usuario
    GW-->>BO: Resultado de la operación
```

---

## Notas especiales

- **BFF, no microservicio de dominio**: concentra 20 controllers y 21 services que son en su mayoría proxies con lógica hacia microservicios `corporate-*`/`business-*`. Es un punto único de acoplamiento del canal B2B.
- **Estructura Express clásica** (`routes/controllers`, `services`, `models`, `mq`, `validation`) — no NestJS ni `src/`.
- **Mercado público vía XML** (`MP_XML_URL`, express-xml-bodyparser): integra el canal estatal con payloads XML.
- Solapa dominio con `portal-backoffice-perucompras` (frontend) y `public-market-*` — verificar límites de responsabilidad.

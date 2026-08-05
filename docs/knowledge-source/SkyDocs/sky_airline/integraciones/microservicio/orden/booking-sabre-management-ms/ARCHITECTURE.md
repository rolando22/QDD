# booking-sabre-management-ms
> Versión: 1.0.0 | Última actualización: 01-05-2026

Servicio de emisión inicial de reservas contra Sabre. Recibe una reserva ya armada con sus pagos,
genera el XML requerido por Sabre para emitir tickets aéreos o EMD de ancillaries y soporta pagos
mixtos con TravelBank cuando el detalle de pago lo incluye.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posición en el sistema

- **Me llaman**: consumidores internos que necesitan emitir la reserva inicial vía `POST /v1/booking/sws/air-ticketing` o pagar ancillaries vía `POST /v1/booking/sws/emd-misc`.
- **Llamo a**: Sabre SOAP H2 (`https://webservices.cert.platform.sabre.com/H2`), Sabre SSO/DC (`https://airline.api.cert.platform.sabre.com/v4/dc/login`), Sabre session manager client y Wallet Config Variables (`MAPPED_BIN_SABRE`).
- **Relacionado con**: `reservation-management-sabre-ms`, que cubre una superficie Sabre más amplia para lectura/cambios/ticketing; este repo deja una API más acotada para la emisión inicial desde dominio orden.

---


---

## Stack

- Runtime: Node.js 22 + NestJS 10.4.15
- HTTP: `@nestjs/axios` con timeout QA `15000` y `maxRedirects` `5`
- Auth: `@skyairline/lib-auth` para `@Scopes`, pero la protección efectiva local solo valida header `token`
- Sabre: `@skyairline/sabre-session-manager-client`, SOAP H2 y DC login
- Config externa: `@skyairline/lib-microservice-core` + `ConfigurationScheduleModule`
- Base de datos: dependencias Mongoose presentes, pero Mongo está comentado y no hay schemas/gateways activos
- Mensajería: dependencia RabbitMQ presente, pero módulo Rabbit está comentado y no hay publishers/subscribers activos
- Puerto local: `3001` en `npm run start:dev`

---

## Contratos HTTP

| Método | Ruta | Auth real | Caso de uso |
|--------|------|-----------|-------------|
| `POST` | `/v1/booking/sws/air-ticketing` | `SoapSabreAuthGuard` exige header `token`; `@Scopes('create:booking')` queda declarado | Emite tickets aéreos con `AirTicketRQ` v1.3.0 para un PNR y payment details. |
| `POST` | `/v1/booking/sws/emd-misc` | `SoapSabreAuthGuard` exige header `token`; `@Scopes('create:booking')` queda declarado | Designa impresora y emite EMD para ancillaries con `CollectMiscFeeRQ`. |

El `token` esperado no es un JWT de negocio validado por el guard; se usa como `BinarySecurityToken`
en los XML SOAP hacia Sabre.

---

## Capacidades Principales

| Clase | Entrada | Qué hace |
|-------|---------|----------|
| `CreateBookingInteractor` | `{ pnr, countryCode, paymentDetails[] }` + header `token` | Obtiene tarjeta técnica desde `MAPPED_BIN_SABRE`, detecta TravelBank, autoriza TravelBank si aplica y emite ticket con `AirTicketRQ`. |
| `CreateEmdUseInteractor` | `agentPOS`, `pnrLocator`, pasajeros, ancillaries, `paymentDetails[]` + header `token` | Designa impresora, arma fees por pasajero/ancillary y ejecuta `CollectMiscFeeRQ`; tolera el caso Sabre donde el EMD fue emitido aunque falle el update del PNR. |
| `CardDataInteractor` | `fop`, `method` | Consulta Wallet Config Variables y traduce método de pago a BIN, card code, expiración y approval code técnico para Sabre. |
| `ProcessTravelBankInteractor` | payment detail TravelBank + token Sabre | Abre sesión SSO/DC para el usuario TravelBank, ejecuta `PaymentRQ` y devuelve `accountNumber` + `ApprovalCode`. |
| `InitSSOInteractor` | `userId`, `usedBy` | Pide sesión al session manager con uso fijo `travel-bank`, hace login DC y libera la sesión. |
| `DesignatePrinterInteractor` | token Sabre | Ejecuta `DesignatePrinterRQ` antes de emitir EMD. |

---

## Flujo Principal: Ticket Aéreo

```mermaid
sequenceDiagram
    participant Caller as Servicio caller
    participant BSM as booking-sabre-management-ms
    participant WCV as Wallet Config Variables
    participant SSM as Sabre Session Manager
    participant DC as Sabre DC Login
    participant Sabre as Sabre SOAP H2

    Caller->>BSM: POST /v1/booking/sws/air-ticketing (token, pnr, countryCode, paymentDetails)
    BSM->>WCV: Lee MAPPED_BIN_SABRE
    BSM->>BSM: Selecciona tarjeta técnica por fop/method o fallback CASH
    alt paymentDetails incluye travel-bank
        BSM->>SSM: fetchSessionToken("travel-bank")
        BSM->>Sabre: SSO_GenerateTokenRQ
        BSM->>DC: GET /v4/dc/login?jipcc=H2DC
        BSM->>Sabre: PaymentRQ Auth TravelBank
        BSM->>SSM: releaseSessionToken()
    end
    BSM->>Sabre: AirTicketRQ v1.3.0 con BasicFOP o EnhancedMultipleFOP
    Sabre-->>BSM: AirTicketRS ApplicationResults
    BSM-->>Caller: success=true o error Nest
```

---

## Flujo Principal: EMD de Ancillaries

```mermaid
sequenceDiagram
    participant Caller as Servicio caller
    participant BSM as booking-sabre-management-ms
    participant WCV as Wallet Config Variables
    participant Sabre as Sabre SOAP H2

    Caller->>BSM: POST /v1/booking/sws/emd-misc
    BSM->>Sabre: DesignatePrinterRQ
    BSM->>WCV: Lee MAPPED_BIN_SABRE
    opt pago TravelBank
        BSM->>Sabre: PaymentRQ Auth TravelBank
    end
    BSM->>Sabre: CollectMiscFeeRQ con pasajero, ancillary y forma de pago
    alt Sabre responde Success
        BSM-->>Caller: MISC Services successfully
    else ApplicationError con EMD ISSUED e IssuedDocumentNumber
        BSM-->>Caller: success=true para evitar reintento duplicado
    else Error real
        BSM-->>Caller: NotFound/InternalServerError
    end
```

---

## Configuración QA Relevante

| Config | Valor QA | Uso |
|--------|----------|-----|
| `clients.sabre_soap.url` | `https://webservices.cert.platform.sabre.com/H2` | Endpoint SOAP para `AirTicketRQ`, `CollectMiscFeeRQ`, `PaymentRQ`, `DesignatePrinterRQ` y `SSO_GenerateTokenRQ`. |
| `clients.sabre_sso_login.url` | `https://airline.api.cert.platform.sabre.com/v4/dc/login` | Login DC con cookie `h2logintoken` para recuperar datos TravelBank. |
| `clients.sabre_sso_gen_token.soap_customer_app_id` | `SWS1:SBR-DCMC:657e368ef5` | Application id usado al generar token SSO. |
| `clients.card_data.mapped_bin_sabre_variable_name` | `MAPPED_BIN_SABRE` | Variable externa que mapea fop/method a tarjeta técnica Sabre. |
| `clients.card_data.sabre_card_expiration_date` | `2030-03` | Expiración técnica para AirTicketing. |
| `clients.card_data.sabre_card_approval_code` | `1111` | Approval code técnico usado cuando no viene de TravelBank. |

---

## Datos y Persistencia

- No hay persistencia activa en el repo.
- `MongooseModule` y `RabbitMQModule` están comentados en `InfraestructureModule`.
- `configuration-qa-k8s/booking-sabre-management-ms.yml` mantiene el bloque Mongo comentado, con credenciales históricas visibles en comentario.
- La dependencia de datos operacional es externa: `MAPPED_BIN_SABRE` en Wallet Config Variables y los tokens/sesiones de Sabre.

---

## Notas Especiales y Riesgos Detectados

| Severidad | Nota | Evidencia | Recomendación |
|-----------|------|-----------|---------------|
| Alta | `SoapSabreAuthGuard` solo exige que exista header `token`; no valida JWT, issuer, scope ni sesión Sabre. | `src/microservice/user-interface/guards/soap-sabre-auth.guard.ts` | Confirmar que el caller ya entrega un token Sabre seguro; si no, agregar validación real o renombrar el contrato para no aparentar auth de negocio. |
| Alta | Hay `console.log` con token Sabre, XML completo, TravelBank y respuestas externas. | `CreateBookingInteractor`, `ProcessTravelBankInteractor`, `InitSSOInteractor`, `SSOClient`, `MISCServicesRequestClient` | Reemplazar por logger con enmascaramiento de token, accountNumber, approvalCode y XML de pago. |
| Media | `PaymentRQClient` contiene datos fijos de POS, RecordLocator y pasajero (`TMLBKG`, `FIONA FOSTER`, fechas 2023). | `payment-rq.client.ts` | Validar con Sabre si son placeholders aceptados o deben salir del payload real/config. |
| Media | El parámetro `usedBy` de `InitSSOInteractor.execute` se ignora y siempre se pide sesión con `travel-bank`. | `init.sso.interactor.ts` | Eliminar el parámetro o respetarlo para evitar confusión operacional. |
| Media | La configuración Rabbit/Mongo existe como código muerto comentado y puede hacer pensar que el servicio consume bus o persiste datos. | `infraestructure.module.ts`, `persistence.module.ts`, `rabbit.configuration.ts` | Quitar módulos no usados o documentar explícitamente que son plantilla inactiva. |

---

## Lecturas Realizadas

- `README.md`: starter NestJS genérico, sin contexto de negocio útil.
- `configuration-qa-k8s/booking-sabre-management-ms.yml`: URLs Sabre, card data y Swagger.
- Controllers: `air-ticketing.controller.ts`.
- Interactors: `create-booking`, `create-emd`, `card-data`, `process-travel-bank`, `init.sso`, `designate-printer`, `validate`.
- Clientes externos: `soap.client.ts`, `air-ticketing-v2-request.client.ts`, `misc-services-request.client.ts`, `payment-rq.client.ts`, `sso.client.ts`.

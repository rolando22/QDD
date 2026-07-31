# reservation-management-sabre-ms
> Versión: 1.3.2 | Última actualización: 01-05-2026

Servicio que ejecuta comandos de gestión de reservas directamente contra Sabre. Permite obtener PNRs, cambiar contexto, designar impresora, emitir tickets, cobrar ancillaries/EMD, procesar exchanges y cerrar o descartar transacciones usando sesiones Sabre SOAP. Es una pieza operativa para flujos Wallet/Payment Link que necesitan emitir o modificar una reserva ya creada.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posición en el sistema

- **Me llaman**: `process-payment-link-bl`, `sky-ms-wallet-bo` y otros flujos Wallet/Payment Link que necesitan leer o emitir PNRs en Sabre.
- **Llamo a**: Sabre SOAP (`webservices.cert.platform.sabre.com/H2`), Sabre SSO GenerateToken (`airline.webservices.cert.platform.sabre.com/stl`), Sabre DC login (`airline.api.cert.platform.sabre.com/v4/dc/login`), `sabre-session-manager-client`, `wallet-config-variables-lib`.
- **Downstream de mí**: Sabre SWS/DC y la variable Wallet `MAPPED_BIN_SABRE` para mapear FOP/slug a tarjetas técnicas.

---


---

## Stack

- Runtime: Node.js 18 + NestJS 9.4.0
- HTTP: Controllers NestJS + `@nestjs/axios`
- Integración externa: Sabre SOAP/XML + Sabre DC SSO
- Auth: `AuthCloudGuard` global + `SoapSabreAuthGuard` por endpoint
- Config: `@skyairline/lib-microservice-core`
- Helpers: `@skyairline/sabre-session-manager-client`, `@skyairline/wallet-config-variables-lib`, `xml-js`
- Puerto local: `3001` en `npm run start:dev`

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `ObtainReservationInteractor` | `POST /sabre/reservation` | Wrapper sobre `JustObtainReservationInteractor`; obtiene reserva y price quote desde Sabre para un PNR. |
| `JustObtainReservationInteractor` | `POST /sabre/reservation-2` | Ejecuta `GetReservationRQ` stateful con `ITINERARY` y `PRICE_QUOTE`, `ShowTicketStatus=true` y `UnmaskCreditCard=true`. |
| `ChangeContextInteractor` | `POST /sabre/change-context` | Ejecuta `ContextChangeRQ` para mover la sesión Sabre a otra ciudad/contexto. |
| `DesignatePrinterInteractor` | `POST /sabre/designate-printer` | Ejecuta `DesignatePrinterRQ`; requerido antes de algunos procesos de emisión/ticketing. |
| `AirTicketingInteractor` | `POST /sabre/air-ticketing` | Emite ticket con `AirTicketLLSRQ` legacy; arma FOP con tarjeta técnica o TravelBank. |
| `AirTicketingV2Interactor` | `POST /sabre/air-ticketing-v2` | Emite ticket con `AirTicketRQ` v1.3, PNR explícito, country code y postprocessing `EndTransaction`/`GhostTicketCheck`. |
| `MISCServicesInteractor` | `POST /sabre/misc-services` | Cobra ancillaries/EMD con `CollectMiscFeeRQ`, asociando fees por pasajero y segmentos. |
| `AERRQInteractor` | `POST /sabre/aerrq` | Procesa exchange por pasajero/ticket con `AER_RQ`; valida formato, paga con tarjeta/TravelBank y continúa si falla un pasajero posterior al primero. |
| `SaveReservationInteractor` | `POST /sabre/save-reservation` | Ejecuta `PassengerDetailsRQ` con `EndTransaction` y email para guardar la reserva. |
| `CloseSessionInteractor` | `POST /sabre/close-session` | Ejecuta `SessionCloseRQ` con el token Sabre del header. |
| `IgnoreTransactionInteractor` | `POST /sabre/ignore-transaction` | Ejecuta `IgnoreTransactionLLSRQ` para descartar cambios previos en la sesión. |
| `ProcessTravelBankInteractor` | Usado por ticketing, misc y exchange | Loguea al usuario TravelBank vía SSO/DC, autoriza monto en Sabre `PaymentRQ` y devuelve `accountNumber` + `ApprovalCode`. |
| `CardDataInteractor` | Usado por ticketing, misc y exchange | Lee `MAPPED_BIN_SABRE` desde Wallet config y obtiene tarjeta técnica por `fop` + `slug`; si no encuentra, cae a CASH/CASH. |
| `InitSSOInteractor` | Usado por TravelBank | Obtiene sesión desde `sabre-session-manager-client`, genera OpenToken y hace login DC para leer datos TravelBank. |

---

## HTTP API

**Base path**: `/sabre`

| Método | Endpoint | Auth | Descripción |
|--------|----------|------|-------------|
| `POST` | `/sabre/reservation` | `AuthCloudGuard` + header `token` + scope `read:pnr` | Obtiene reserva/price quote de un PNR desde Sabre. Payload: `{ pnr }`. |
| `POST` | `/sabre/reservation-2` | `AuthCloudGuard` + header `token` + scope `read:pnr` | Versión directa de lectura de PNR. Payload: `{ pnr }`. |
| `POST` | `/sabre/change-context` | `AuthCloudGuard` + header `token` + scope `write:context` | Cambia ciudad/contexto de la sesión. Payload: `{ cityCode }`. |
| `POST` | `/sabre/designate-printer` | `AuthCloudGuard` + header `token` + scope `write:printer` | Designa impresora por país. Payload: `{ countryCode }`. |
| `POST` | `/sabre/air-ticketing` | `AuthCloudGuard` + header `token` + scope `write:ticketing` | Emite ticket legacy con payment details. |
| `POST` | `/sabre/air-ticketing-v2` | `AuthCloudGuard` + header `token` + scope `write:ticketing` | Emite ticket v2 con `{ paymentDetails[], pnr, countryCode }`. |
| `POST` | `/sabre/misc-services` | `AuthCloudGuard` + header `token` + scope `write:misc` | Cobra ancillaries/EMD por pasajero/segmento. |
| `POST` | `/sabre/aerrq` | `AuthCloudGuard` + header `token` + scope `write:aerrq` | Procesa exchange/ticket retained por lista de tickets y pasajeros. |
| `POST` | `/sabre/save-reservation` | `AuthCloudGuard` + header `token` + scope `write:save` | Guarda reserva con EndTransaction. |
| `POST` | `/sabre/close-session` | `AuthCloudGuard` + header `token` + scope `write:close` | Cierra sesión Sabre. |
| `POST` | `/sabre/ignore-transaction` | `AuthCloudGuard` + header `token` + scope `write:ignore` | Descarta cambios pendientes de la sesión. |

`SoapSabreAuthGuard` solo valida que exista el header `token`; no valida que el token sea auténtico en Sabre antes de ejecutar el interactor. La validación real de scopes queda en `AuthCloudGuard`/`@Scopes`.

---

## Dependencias externas (HTTP/SOAP)

| Servicio | Config key URL | URL en QA | Cuándo lo llama |
|----------|----------------|-----------|-----------------|
| Sabre SOAP/SWS | `CLIENT_SABRE_SOAP_URL` | `https://webservices.cert.platform.sabre.com/H2` | Todos los comandos SOAP: `GetReservationRQ`, `ContextChangeRQ`, `DesignatePrinterRQ`, `AirTicketRQ`, `CollectMiscFeeRQ`, `AER_RQ`, `PassengerDetailsRQ`, `SessionCloseRQ`, `IgnoreTransactionRQ`, `PaymentRQ`. |
| Sabre SSO GenerateToken | `CLIENT_SABRE_SSO_GEN_TOKEN_URL` | `https://airline.webservices.cert.platform.sabre.com/stl` | `ProcessTravelBankInteractor` genera token SSO para login TravelBank. |
| Sabre DC Login | `CLIENT_SABRE_SSO_LOGIN_URL` | `https://airline.api.cert.platform.sabre.com/v4/dc/login` | Login con cookie `h2logintoken` para obtener `travelBankDetails`. |
| Sabre session manager | librería `@skyairline/sabre-session-manager-client` | Configurada por librería | `InitSSOInteractor` pide y libera sesión temporal `travel-bank`. |
| Wallet config variables | `MAPPED_BIN_SABRE_VARIABLE_NAME` | `MAPPED_BIN_SABRE` | `CardDataInteractor` resuelve tarjeta técnica por FOP/slug. |

---

## Variables de entorno relevantes

```text
CLIENT_SABRE_SOAP_URL             # endpoint SOAP Sabre H2
SOAP_CONVERSATION_ID              # conversación ebXML
SOAP_ORGANIZATION                 # organización Sabre, QA H2
SOAP_DOMAIN                       # dominio Sabre, QA H2
SOAP_FROM                         # party id origen
SOAP_TO                           # party id destino
SOAP_CUSTOMER_APP_ID              # app id SSO
SOAP_DURATION                     # duración del token SSO
MAPPED_BIN_SABRE_VARIABLE_NAME    # variable Wallet con BIN/cardCode por FOP/slug
SABRE_CARD_EXPIRATION_DATE        # expiración técnica para FOP no TravelBank
SABRE_CARD_APPROVAL_CODE          # approval code técnico para FOP no TravelBank
CLIENT_SABRE_SSO_GEN_TOKEN_URL    # SSO GenerateTokenRQ
CLIENT_SABRE_SSO_LOGIN_URL        # DC login para TravelBank
```

---

## Flujo principal

```mermaid
sequenceDiagram
    participant Caller as Wallet / Payment Link caller
    participant RMS as reservation-management-sabre-ms
    participant CFG as Wallet config variables
    participant SOAP as Sabre SOAP H2
    participant SSO as Sabre SSO/DC

    Caller->>RMS: POST /sabre/air-ticketing-v2 (token, pnr, paymentDetails)
    RMS->>CFG: Lee MAPPED_BIN_SABRE por fop + slug
    CFG-->>RMS: bin, cardCode
    alt pago incluye TravelBank
        RMS->>SSO: fetch session + GenerateTokenRQ + DC login
        SSO-->>RMS: travelBankDetails.accountNumber
        RMS->>SOAP: PaymentRQ Auth con cuenta TravelBank
        SOAP-->>RMS: ApprovalCode
    end
    RMS->>SOAP: AirTicketRQ / AirTicketLLSRQ con FOP
    SOAP-->>RMS: ApplicationResults
    alt status NotProcessed
        RMS-->>Caller: 400 con gatewayResponse Sabre
    else emitido
        RMS-->>Caller: OK con ApplicationResults
    end
```

### Flujo exchange AERRQ

```mermaid
sequenceDiagram
    participant Caller as Caller
    participant RMS as reservation-management-sabre-ms
    participant SOAP as Sabre SOAP H2

    Caller->>RMS: POST /sabre/aerrq (tickets[], passengers[], paymentDetails[])
    RMS->>RMS: Valida formato de tickets, pasajeros, monto y currency
    loop por pasajero/ticket
        RMS->>SOAP: AER_RQ TicketRetained
        SOAP-->>RMS: AER_RS.AERDetails
        alt primer ticket falla
            RMS-->>Caller: FIRST_TICKET_FAILED
        else ticket posterior falla
            RMS->>RMS: Registra error y continúa
        else ticket emitido
            RMS->>RMS: Agrega respuesta exitosa
        end
    end
    RMS-->>Caller: success=true solo si todos los tickets fueron exitosos
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
npm run build
```

Variables: ver `configuration-qa-k8s/reservation-management-sabre-ms.yml`. El `README.md` actual es el template inicial de GitLab y no contiene setup funcional del dominio.

---

## Notas especiales

- El repo no tiene MongoDB ni RabbitMQ/Kafka funcional en `src/microservice`; el detector ve `@nestjs/microservices`/dependencias, pero no hay consumers/producers.
- El endpoint `air-ticketing-v2` usa `AirTicketRQ` de `http://services.sabre.com/sp/air/ticket/v1_3`, mientras `air-ticketing` usa `AirTicketLLSRQ` legacy.
- TravelBank se maneja como FOP `BT`: primero autoriza por `PaymentRQ`, luego inserta `ApprovalCode` y `accountNumber` en ticketing, misc services o AERRQ.
- `CardDataInteractor` usa `SABRE_CARD_EXPIRATION_DATE=2030-03` y `SABRE_CARD_APPROVAL_CODE=1111` para la tarjeta técnica cuando no es TravelBank.
- `InitSSOInteractor.execute(userId, usedBy)` ignora el parámetro `usedBy` y siempre pide sesión con `travel-bank`.

---

## Problemas detectados

| Prioridad | Problema | Ubicación | Sugerencia |
|-----------|----------|-----------|------------|
| Alta | `SoapSabreAuthGuard` solo exige que exista el header `token`; no valida formato, vigencia ni ownership del token Sabre. | `src/microservice/user-interface/guards/soap-sabre-auth.guard.ts:8-16` | Validar token contra sesión Sabre o dejar claro que el token solo se acepta desde callers confiables con scopes. |
| Alta | El flujo AERRQ calcula `otherPayments` con `method !== 'travel-bank' || fop !== 'travel-bank'`; con OR casi cualquier pago TravelBank queda incluido si uno de los campos no coincide, inflando `otherPaymentsTotal`. | `src/microservice/application-core/sabre/use-cases/aerrq.interactor.ts:147-151` | Cambiar a condición AND o normalizar una sola propiedad de FOP antes de calcular totales. |
| Media | Hay muchos `console.log`/`console.error` en ticketing v1/v2 y clientes SOAP que imprimen cardData, TravelBank, XML/FOP y respuestas Sabre. | `src/microservice/application-core/sabre/use-cases/air-ticketing*.interactor.ts`, `src/microservice/infraestructure/microservice-clients/soap-client/air-ticketing*.client.ts` | Reemplazar por logs estructurados con enmascaramiento de BIN/accountNumber/approvalCode. |
| Media | `InitSSOInteractor` recibe `usedBy`, pero usa siempre `this.USED_BY = 'travel-bank'`; no sirve para otros casos aunque la firma sugiera extensibilidad. | `src/microservice/application-core/sabre/use-cases/init.sso.interactor.ts:10-16` | Usar el parámetro o eliminarlo del contrato para evitar supuestos falsos. |
| Media | `SABRE_CARD_APPROVAL_CODE` y expiraciones TravelBank `2025-07`/`0330` son valores técnicos hardcodeados/configurados, no approval codes reales del procesador salvo en TravelBank `PaymentRQ`. | `configuration-qa-k8s/reservation-management-sabre-ms.yml:8-9`, clientes `air-ticketing*`/`aerrq`/`misc-services` | Confirmar con negocio/Sabre si siguen siendo valores permitidos; mover constantes a config trazable por ambiente. |

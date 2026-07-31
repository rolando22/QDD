# business-credit-line
> Versión: 1.3.1 | Última actualización: 30-04-2026

Gestiona la solicitud corporativa de línea de crédito y el código de seguridad que habilita pagos con crédito corporativo. Valida identidad y roles del usuario, guarda códigos temporales en MongoDB y dispara correos operativos mediante el publicador corporativo.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.5.0`
- **LLM**: `unknown-session-model`

---

## Posición en el sistema

- **Me llaman**: frontales corporativos o backoffice que necesiten pedir cupo, validar código de seguridad o generar códigos para usuarios.
- **Llamo a**: `business-management` por HTTP para recuperar la empresa solicitante antes de enviar una solicitud de línea de crédito.
- **Llamo a**: `corporate-publisher-ms` por HTTP para enviar correos de solicitud de crédito y códigos de seguridad.
- **Downstream de mí**: MongoDB `business_security_qa_db.securityCodes`, con códigos hasheados y vencimiento por TTL.

---


---

## Stack

- Runtime: Node.js 18 + NestJS 9.4.0
- Base de datos: MongoDB/Mongoose 8.7.0, colección `securityCodes`
- HTTP: `@nestjs/axios` 2.0.0
- Auth: `@skyairline/lib-auth` 3.1.1 + Passport JWT
- Config: `@skyairline/lib-microservice-core` 2.5.0 + `ConfigurationScheduleModule`
- Puerto local: `3000` en `npm run start:dev`

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `CreateCreditLineRequestInteractor` | `POST /credit-line/` | Recupera la empresa en `business-management`, define correo destino por país (`CL`/`PE`) y pide a `corporate-publisher-ms` enviar el correo de solicitud de crédito. |
| `RequestSecurityCodeInteractor` | `POST /security/code` | Borra códigos previos del usuario, genera OTP de 6 dígitos, guarda hash bcrypt y envía el código por correo al usuario autenticado. |
| `ValidateSecurityCodeInteractor` | `POST /security/verify` | Busca el código del usuario, controla vencimiento e intentos máximos, compara bcrypt y borra el código si fue válido o si expiró/se bloqueó. |
| `RequestSecurityCodeFromBackofficeInteractor` | `POST /backoffice/security/code` | Permite al backoffice generar un código para un usuario indicado en el body y enviarlo por correo usando la misma plantilla corporativa. |

---

## HTTP API

| Método | Endpoint | Auth | Descripción |
|--------|----------|------|-------------|
| `POST` | `/credit-line/` | `AuthGuard('jwt')` + `RolesGuard`; scope `create:request-credit-line`; roles `BUSINESS_ADMIN`, `ADMIN` | Solicita alta, aumento, reducción o cierre de línea de crédito. Requiere `businessId`, `creditLineRequestType` y header `token`. |
| `POST` | `/security/code` | `AuthGuard('jwt')` + `RolesGuard`; scope `create:security-code`; roles corporativos de compra/pago/admin | Genera un código `credit_line_payment` para el usuario del token y lo envía por correo. |
| `POST` | `/security/verify` | `AuthGuard('jwt')` + `RolesGuard`; scope `read:security-code`; mismos roles de solicitud | Valida el código enviado por el usuario y lo consume si es correcto. |
| `POST` | `/backoffice/security/code` | `AuthGuard('multiple-jwt')`; scope `create:security-code`; roles backoffice declarados | Genera código para un usuario informado en el body. El controller declara `@Roles`, pero no aplica `RolesGuard` en este endpoint. |

### DTOs principales

| DTO | Campos | Uso |
|-----|--------|-----|
| `CreditLineRequestDto` | `businessId`, `creditLineRequestType` (`INCREASE-CREDIT`, `DECREASE-CREDIT`, `APPLY-FOR-CREDIT`, `CLOSE-CREDIT`) | Solicitud de línea de crédito. |
| `VerifyRequestDTO` | `code` | Validación del OTP enviado por correo. |
| `RequestSecurityCodeDTO` | `userId`, `firstName`, `lastName`, `email`, `portal` | Generación de código desde backoffice. |

---

## Base de datos MongoDB

| Colección | Campos principales | Estados posibles |
|-----------|-------------------|------------------|
| `securityCodes` | `id_user (ObjectId)`, `type`, `code (bcrypt hash)`, `attempts`, `last_attempt`, `created_at` | `type = credit_line_payment`; no tiene máquina de estados, solo intentos y vencimiento. |

Índices:

- `{ created_at: 1 }` con `expireAfterSeconds: 1800`.
- `{ id_user: 1, type: 1 }`.

Notas:

- El YAML QA configura `request-security-code-interactor.code-expiration-time: 1800`, consistente con el TTL del schema.
- `createOrUpdate()` hace upsert por `{ id_user, type }` y recibe `$inc` para sumar intentos inválidos.

---

## Dependencias externas (HTTP)

| Servicio | Config key URL | URL en QA | Cuándo lo llama |
|----------|----------------|-----------|-----------------|
| `business-management` | `client.business-management.uri` | `http://business-management-auto-deploy.business-management.svc.cluster.local:3000` | `GET /business?businessId=<id>` antes de enviar una solicitud de línea de crédito. |
| `corporate-publisher-ms` | `client.corporate-publisher-ms.uri` | `http://corporate-publisher-ms-auto-deploy.corporate-publisher-ms.svc.cluster.local:3000/v1` | `POST /publish/email` para correos `CORP-CREDIT-REQUEST`, `CORP-SECURITY-CODE` y `CORP-SECURITY-CODE-STATE-PORTAL`. |

---

## Variables de entorno y configuración relevante

```text
mongo.uri                                                     # conexión MongoDB de business_security_qa_db
jwt.secret                                                    # valida token emitido por business-login
jwt.secret_auth_api                                           # valida token SKY Auth API
jwt.secret_legacy_auth_api                                    # valida token legacy SKY
client.business-management.uri                                # servicio business-management
client.business-management.endpoints.get-business             # /business
client.corporate-publisher-ms.uri                             # servicio corporate-publisher-ms
client.corporate-publisher-ms.endpoints.publish-email          # /publish/email
client.corporate-publisher-ms.corp-credit-request-event-template
client.corporate-publisher-ms.corp-security-code-event-template
client.corporate-publisher-ms.state-portal-security-code-event-template
request-security-code-interactor.code-length                  # 6 en QA
request-security-code-interactor.code-expiration-time          # 1800 segundos en QA
validate-security-code-interactor.number-of-attempts           # 3 en QA
```

---

## Flujo principal

```mermaid
sequenceDiagram
    participant CorpFE as Front corporativo/backoffice
    participant BCL as business-credit-line
    participant BM as business-management
    participant Mongo as Mongo securityCodes
    participant Pub as corporate-publisher-ms

    CorpFE->>BCL: POST /security/code (token corporativo)
    BCL->>Mongo: deleteMany({ id_user, type: credit_line_payment })
    BCL->>BCL: Genera OTP, calcula vencimiento y hash bcrypt
    BCL->>Mongo: upsert securityCodes { id_user, type, code hash }
    BCL->>Pub: POST /v1/publish/email evento CORP-SECURITY-CODE
    Pub-->>BCL: Email aceptado
    BCL-->>CorpFE: { data: { expires } }

    CorpFE->>BCL: POST /security/verify { code }
    BCL->>Mongo: findOne({ id_user, type })
    BCL->>BCL: Valida intentos, vencimiento y bcrypt.compare
    BCL->>Mongo: deleteMany({ id_user }) si es válido
    BCL-->>CorpFE: 204 No Content

    CorpFE->>BCL: POST /credit-line/ { businessId, creditLineRequestType }
    BCL->>BM: GET /business?businessId=<id>
    BM-->>BCL: Datos empresa y país
    BCL->>Pub: POST /v1/publish/email evento CORP-CREDIT-REQUEST
    BCL-->>CorpFE: Request created successfully
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
npm run build
```

Variables: ver `<workspace>/configuration-qa-k8s/business-credit-line.yml`.

---

## Notas especiales

- El README local sigue siendo el template de GitLab y además conserva referencias a `business-redirection`, por lo que no describe el comportamiento real del servicio.
- `sendSecurityCodeEmail()` fija `homemarket: 'CL'` para todos los correos de código de seguridad, incluso cuando el usuario viene de otro país o portal.
- El endpoint `/backoffice/security/code` declara roles, pero no aplica `RolesGuard`; en la práctica queda sujeto al JWT múltiple y no a la verificación de rol local.
- El YAML QA contiene secretos JWT, API keys y credenciales MongoDB en claro.

---

## Problemas detectados

| Prioridad | Problema | Ubicación | Sugerencia |
|-----------|----------|-----------|------------|
| Alta | `secretOrKeyProvider` usa `this.configService` dentro de una función exportada; si Passport la ejecuta sin ese binding, la validación `multiple-jwt` puede romperse antes de elegir secreto. | `src/microservice/utils.ts` | Convertirlo en factory con `ConfigService` explícito o enlazar la función al strategy. |
| Media | `/backoffice/security/code` tiene `@Roles(...)` sin `RolesGuard`, por lo que los roles declarados no parecen tener efecto. | `src/microservice/user-interface/controllers/security-code.controller.ts` | Agregar `RolesGuard` o quitar el decorador si no aplica. |
| Media | Los correos de código de seguridad se publican con `homemarket: 'CL'` hardcodeado. | `src/microservice/infraestructure/microservice-clients/http/corporate-publisher-ms.client.ts` | Derivar homemarket desde token, portal o configuración. |

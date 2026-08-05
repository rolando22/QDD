# mfa-handler-ms
> Versión: (ms) | Última actualización: 07-07-2026

Microservicio **manejador de MFA** (multi-factor / segundo factor). Solicita y valida
códigos de seguridad (OTP) para operaciones sensibles del wallet/cuenta, y notifica el
código al usuario. Es el guardián del segundo factor transversal.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `accounts-ms`, `travel-bank-account-management-ms`, wallet (HTTP `security/code`, `security/validate`)
- **Llamo a**: `super-user-profile`, publica notificaciones (`rabbit.emiter`)

---

## Stack
- Node.js + NestJS · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases
| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `request-security-code` | `POST security/code` | Genera y envía el código OTP |
| `validate-security-code` | `POST security/validate` | Valida el OTP ingresado |
| `notification` | interno | Notifica el código |

---

## HTTP API
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/security/code` | Solicitar OTP |
| `POST` | `/security/validate` | Validar OTP |

---

## Flujo principal
```
1. Operación sensible → POST /security/code (envía OTP)
2. Usuario ingresa el código → POST /security/validate
```

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- **Segundo factor** transversal (OTP). Consumido por wallet/cuenta para operaciones sensibles (retiros, cambio de datos).

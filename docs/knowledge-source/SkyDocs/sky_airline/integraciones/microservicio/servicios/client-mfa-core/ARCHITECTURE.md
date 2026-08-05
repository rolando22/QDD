# client-mfa-core
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio **core de MFA por email** (OTP). Genera y valida tokens OTP enviados por email para el segundo factor. Es el motor de OTP que consume `chatbot-bl` (email/otp) y otros flujos.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `chatbot-bl`, flujos que requieren OTP por email (HTTP `v1/mail`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `generate-token` / `validate-token` | Genera/valida OTP por email |

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/mail` | Generar/validar OTP |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Motor de **OTP por email**; consumido por `chatbot-bl` (`mfa-core`). Complementa a `mfa-handler-ms`.

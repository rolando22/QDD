# business-mfa
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio de **MFA del canal B2B**. Gestiona el segundo factor para usuarios corporativos: solicita OTP, valida IPs de confianza (trusted-ip) y activa usuarios. Es el MFA específico del portal corporativo.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: `business-login`, portal corporativo (HTTP `mfa`, `mfa/trusted-ip-check`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `request-otp` | Solicita OTP |
| `search-trusted-ip` | Valida IP de confianza |
| `user-activate` | Activa usuario |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- MFA del **B2B** (OTP + trusted IP); usado por `business-login`. Ver [flujo-corporativo.md](../../../../flujos/flujo-corporativo.md).

# backend-key-auth-service
> Versión: (bl/ms) | Última actualización: 07-07-2026

Microservicio de **autenticación por API key entre servicios**. Registra 'apps' (servicios/clientes) y genera JWTs para la comunicación servicio-a-servicio. Es el emisor de credenciales de backend del ecosistema.

---

## Trazabilidad del documento
- **Generado con**: `sky-map-subsystem` · **Skill version**: `1.2.0` · **LLM**: `claude-opus-4-8`

---

## Posición en el sistema
- **Me llaman**: servicios que necesitan credenciales de backend (HTTP `v1/app`)

---

## Stack
- Node.js + NestJS (Clean Architecture) · MongoDB (Mongoose) · Auth `@skyairline/lib-auth` · Puerto 3000

---

## Use Cases / API
| Interactor | Descripción |
|-----------|-------------|
| `createApp` | Registra una app/servicio |
| `generateJWT` | Genera el JWT |

---

## Setup local
```bash
npm install && npm run start:dev
```

---

## Notas especiales
- Emisor de **credenciales servicio-a-servicio** (API key/JWT). Complementa a `lib-auth`.

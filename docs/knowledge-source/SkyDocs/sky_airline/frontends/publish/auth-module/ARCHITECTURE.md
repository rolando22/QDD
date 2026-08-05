# auth-module
> Versión: 1.3.9 | Última actualización: 14-07-2026

Módulo **compartido de autenticación** (`@skyairline/auth-module`) de Sky. Provee las vistas y la lógica reutilizable de **login, gestión de contraseña y MFA** conectadas a la **Auth Cloud**. Los backoffices y portales del ecosistema *publish* (p. ej. SkyOps y afines) lo montan como `single-spa` para no reimplementar la autenticación: login, recuperación de contraseña, cambio de contraseña y segundo factor (habilitar MFA, escanear QR/TOTP, autorizar).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shells/backoffices del ecosistema publish (single-spa) que delegan aquí su login.
- **Yo llamo (HTTP)**: **Auth Cloud** (`auth.client` / `auth.requests`):
  - `/auth/authenticate` — login
  - `/auth/forgot` · `/auth/change-password` — recuperación / cambio de contraseña
  - `/auth/mfa/enable` · `/auth/mfa/qr` · `/auth/mfa/authorize` — habilitar MFA, obtener QR, autorizar segundo factor
- **Config**: `baseURL` inyectada por el shell al cliente compartido.

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 2.6 |
| MFE | **single-spa** (`@skyairline/auth-module`, publicable — `frontends/publish`) |
| HTTP | Axios (`auth.client.ts`, `global.client.ts`) → Auth Cloud |
| Estado | Vuex (`store/modules/auth`) |
| Validación | schemas (`lib-components/schema`) |
| i18n | vue-i18n |
| Serve dev | `vue-cli-service serve dev/serve.ts` |

---

## Endpoints consumidos (Auth Cloud)

| Método | Endpoint | Uso |
|--------|----------|-----|
| `POST` | `/auth/authenticate` | Login (usuario/clave) |
| `POST` | `/auth/forgot` | Iniciar recuperación de contraseña |
| `POST` | `/auth/change-password` | Cambiar contraseña |
| `POST` | `/auth/mfa/enable` | Habilitar MFA |
| `GET` | `/auth/mfa/qr` | Obtener QR (TOTP) para configurar el segundo factor |
| `POST` | `/auth/mfa/authorize` | Autorizar/verificar el código MFA |

---

## Estructura principal

```
src/lib-components/
├── api/
│   ├── auth.client.ts, global.client.ts
│   └── auth.requests.ts       # authenticate, forgot, change-password, mfa/*
├── auth/                      # lógica de authenticate
├── store/modules/auth
├── views/                     # login, forgot, change-password, mfa (qr/enable/authorize)
├── components/ · schema/ · lang/
```

---

## Flujo principal (login + MFA)

```
1. El shell monta auth-module y setea baseURL de Auth Cloud
2. Usuario ingresa credenciales → POST /auth/authenticate
3. Si requiere MFA:
   - primera vez: GET /auth/mfa/qr → escanea → POST /auth/mfa/enable
   - luego: ingresa código → POST /auth/mfa/authorize
4. Autenticado → el shell continúa
```

---

## Notas especiales

- **Reutilizable, no específico de un portal**: es la pieza de auth común del ecosistema publish; centraliza login + MFA contra Auth Cloud.
- **MFA con QR/TOTP** es la parte no trivial (enable + qr + authorize).
- **Config inyectada por el shell** (sin `.env` propio). Familia `frontends/publish` (patrón `lib-components`).

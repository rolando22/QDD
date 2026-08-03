# app-business-login
> Versión: 1.14.3 | Última actualización: 14-07-2026

Microfrontend de **autenticación del portal Business/Corporativo (empresas)** de Sky. Gestiona el login con **MFA (OTP)**, el **registro de empresas**, la **recuperación de contraseña**, la actualización de datos de usuario y el enrolamiento **Sky Plus** (loyalty). Es la puerta de entrada del portal B2B; una vez autenticado, el shell monta el resto de MFEs `app-business-*`.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell del portal empresas (single-spa / import-map).
- **Yo llamo (HTTP)**:
  - `business-login` (`VUE_APP_BUSINESS_LOGIN_BASEURL`) — `POST /v2/auth/login`, `/v2/auth/verify-otp`, `/v2/auth/resend-otp`.
  - `business-client` (`VUE_APP_BUSINESS_BUSINESS_BASEURL`) — datos de la empresa.
  - `business-users` (`VUE_APP_BUSINESS_USERS_BASEURL`) — usuarios.
- **Feature flags**: **Unleash** (`VUE_APP_UNLEASH_*`) — p. ej. `ENABLE_LOYALTY` (Sky Plus).
- **Auth**: OTP/MFA; subscription keys APIM por servicio.

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue + Composition API |
| MFE | **single-spa** (`@skyairline/app-business-login`, import-map, puerto dev 8084) |
| HTTP | Axios (instancias por servicio en `src/api/`) |
| Feature flags | **Unleash** (proxy client) |
| i18n | vue-i18n (`src/i18n`) |
| Build | vue-cli-service (`local`/`production`) |

---

## Endpoints consumidos

| Método | Endpoint | Servicio | Uso |
|--------|----------|----------|-----|
| `POST` | `/v2/auth/login` | business-login | Login (usuario/clave) |
| `POST` | `/v2/auth/verify-otp` | business-login | Verificar OTP (MFA) |
| `POST` | `/v2/auth/resend-otp` | business-login | Reenviar OTP |
| — | business-client / business-users | business-* | Datos de empresa / usuarios (registro, update) |

---

## Estructura principal

```
src/
├── api/
│   ├── business-login/     # /v2/auth/login, verify-otp, resend-otp
│   ├── business-client/    # datos de empresa
│   └── business-users/     # usuarios
├── components/
│   ├── mfa/                # OTP
│   ├── recovery-password/  # recuperación
│   ├── register-business/  # alta de empresa
│   ├── sky-plus/           # loyalty (Unleash)
│   └── user-info-update/
├── constants/ · lib/ · i18n/
```

---

## Feature Flags (Unleash)

| Flag | Efecto |
|------|--------|
| `ENABLE_LOYALTY` | Habilita el enrolamiento/beneficios Sky Plus |

---

## Flujo principal (login + MFA)

```
1. Shell monta el MFE en el portal empresas
2. Usuario ingresa credenciales → POST /v2/auth/login
3. Backend responde challenge OTP → componente mfa
4. Usuario ingresa OTP → POST /v2/auth/verify-otp (o resend-otp)
5. Autenticado → shell monta app-business-* (navbar, management, passengers, etc.)
```

---

## Notas especiales

- **Login v2 con MFA obligatorio** (OTP): la seguridad es el core, no un login simple.
- **Puerta del portal B2B**: habilita la familia `app-business-*` (navbar, header, management, passengers).
- **Unleash** para loyalty (Sky Plus) — degradación controlada por flag.

# app-sky-login
> Versión: 1.7.0 | Última actualización: 07-07-2026

Microfrontend de **login** del portal (nuevo flujo). Provee el inicio de sesión
del pasajero: formulario de login, login social, recuperación y cambio de
contraseña. Se monta en el shell `retail` (nuevo flujo de login, seleccionable
por feature flag `enableNewLoginFlow`).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me monta**: shell `retail` cuando `enableNewLoginFlow` está ON (ver `retail`)
- **Llamo a** (vía clients): Firebase (`firebase`), auth (`auth`), perfil de usuario (`clientsUserProfile` → `/v1/profile`), Travel Bank (`travelBankAccount.client`)
- **Emite**: `CustomEvent('clear-fields')` (limpieza de formulario)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 3 + TypeScript |
| MFE | single-spa-vue |
| UI | ant-design-vue + `eslint-plugin-vuejs-accessibility` |
| Auth | Firebase (client) |
| Tests | Jest (`@vue/vue3-jest`) |
| Package name | `@skyairline/app-sky-login` |

---

## Estructura principal

```
src/
├── views/
│   ├── LoginSection.vue           # sección de login
│   ├── RestorePassword.vue · SetNewPassword.vue   # recuperación/cambio
├── components/
│   ├── LoginForm.vue · LoginDrawer.vue · LoginFooter.vue
│   ├── SocialLogin.vue            # login social
│   ├── RestorePasswordRequest.vue · NewPasswordForm.vue
├── (clients)
│   ├── auth.ts · firebase.ts
│   ├── clientsUserProfile.client.ts   # /v1/profile
│   ├── travelBankAccount.client.ts
│   └── IPayloadToUpdateProfile.ts
```

---

## Servicios / endpoints consumidos

| Servicio | Endpoint | Uso |
|----------|----------|-----|
| Auth / Firebase | (auth, firebase) | Login (email + social) |
| User profile | `/v1/profile` | Datos del usuario tras login |
| Travel Bank | (travelBankAccount) | Saldo/cuenta Travel Bank |

---

## CustomEvents

| Evento | Uso |
|--------|-----|
| `clear-fields` | Limpia los campos del formulario (reset entre vistas) |

---

## Flujo principal

```
1. El shell retail monta el MFE (nuevo flujo, feature flag ON)
2. LoginSection/LoginForm → login (email o SocialLogin)
3. auth + firebase → autentica
4. clientsUserProfile → carga /v1/profile; travelBankAccount → saldo
5. RestorePassword/SetNewPassword → recuperación de contraseña si aplica
```

---

## Setup local

```bash
npm install
npm run serve
npm run test:unit
```

---

## Notas especiales

- Es el **nuevo flujo de login** (el shell `retail` lo monta con `enableNewLoginFlow` ON; si está OFF, no monta).
- Backend asociado: `sky-login-bff` / `accounts-ms`.

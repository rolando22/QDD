# app-sky-registeraccount
> Versión: 1.5.0 | Última actualización: 07-07-2026

Microfrontend de **registro de cuenta** del portal. Es el asistente por pasos con
el que un nuevo usuario crea su cuenta Sky: datos personales, credenciales,
aceptación de términos y consentimiento de marketing, con validación de riesgo/
fraude y verificación por email. Se monta en la ruta `/register` del shell
`retail` (flujo legacy, seleccionable por feature flag).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me monta**: shell `retail` en `/register` cuando `enableNewRegistryFlow` está OFF (ver `retail`)
- **Llamo a** (vía clients): Firebase Auth (`auth-firebase`), web API de cuentas (`web-api`), términos (`sky-terms` → `/v1/accepted-terms/latest`, `/v1/accepted-marketing`), riesgo (`/v1/risk-check`, `/v1/risk/status`, `/v1/attemp/login`)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 3 + TypeScript |
| MFE | single-spa-vue |
| UI | ant-design-vue + `eslint-plugin-vuejs-accessibility` |
| Auth | Firebase (client) |
| Tests | Jest (`@vue/vue3-jest`) |
| Package name | `@skyairline/app-sky-registeraccount` |

---

## Estructura principal

```
src/
├── components/
│   ├── SkyStepper.vue                 # wizard por pasos
│   ├── FirstStep.vue · SecondStep.vue · ThirdStep.vue
│   ├── HomeMarketAlert.vue · ModalMail.vue · FooterRegister.vue
├── (clients)
│   ├── auth-firebase.client.ts / auth-firebase.requests.ts
│   ├── web-api.client.ts / web-api.requests.ts
│   ├── sky-terms.client.ts
│   └── create-user.interface.ts
```

---

## Servicios / endpoints consumidos

| Servicio | Endpoints | Uso |
|----------|-----------|-----|
| Firebase Auth | (auth-firebase) | Creación de credenciales |
| Web API (cuentas) | (web-api) | Alta de la cuenta |
| Terms & Marketing | `/v1/accepted-terms/latest`, `/v1/accepted-marketing` | T&C y consentimiento |
| Riesgo/fraude | `/v1/risk-check`, `/v1/risk/status`, `/v1/attemp/login` | Antifraude en el registro |

---

## Flujo principal

```
1. El shell retail monta el MFE en /register (flujo legacy por feature flag)
2. SkyStepper → FirstStep/SecondStep/ThirdStep (datos, credenciales, T&C)
3. risk-check valida fraude durante el proceso
4. auth-firebase + web-api → crea la cuenta
5. ModalMail → verificación por email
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

- Es el **flujo de registro legacy**; el shell `retail` lo usa cuando `enableNewRegistryFlow` está OFF (el nuevo flujo usa `app-accounts`).
- Backend asociado: `accounts-ms` / `sky-login-bff` (riesgo y alta de cuenta).

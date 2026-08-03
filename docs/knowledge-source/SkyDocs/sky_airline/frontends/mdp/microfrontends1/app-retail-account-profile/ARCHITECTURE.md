# app-retail-account-profile
> Versión: 1.2.0 | Última actualización: 07-07-2026

Microfrontend del **perfil de cuenta** del portal retail. Es la pantalla donde el
pasajero ve y edita sus datos personales: información de contacto, documentos de
identificación, teléfono, y aceptación de términos y condiciones. Se monta en la
ruta `/profile/sky-my-profile` del shell `retail`.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me monta**: shell `retail` en `/profile/sky-my-profile` (junto a `app-retail-sidebar`)
- **Llamo a** (vía `service/`): `accounts-ms` (`accountMs.client`), `sky-login-bff` (`loginBff.client`), user profile (`clientsUserProfile.client`), términos y condiciones (`termsAndConditions.client` → `/v1/accepted-terms`)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 3 + TypeScript (`vue-class-component`) |
| MFE | single-spa-vue |
| Estado | Pinia |
| Utils | `@vueuse/core`, `@vueuse/integrations` |
| UI | ant-design-vue + `vue-tel-input` (teléfono) |
| Ruteo | vue-router |
| HTTP | Axios |
| Package name | `@skyairline/app-retail-account-profile` |

---

## Estructura principal

```
src/
├── views/
│   └── MyProfileForm.vue        # formulario de perfil
├── service/
│   ├── accountMs.client.ts          # accounts-ms
│   ├── loginBff.client.ts           # sky-login-bff
│   ├── clientsUserProfile.client.ts # perfil de usuario
│   └── termsAndConditions.client.ts # /v1/accepted-terms
├── data/ · components/ · config/ · utils/ · scss/ · assets/
```

---

## Servicios consumidos

| Servicio | Cliente | Uso |
|----------|---------|-----|
| `accounts-ms` | `accountMs.client` | Datos de la cuenta |
| `sky-login-bff` | `loginBff.client` | Actualización de perfil/identidad |
| User profile | `clientsUserProfile.client` | Perfil del usuario |
| Terms & Conditions | `termsAndConditions.client` (`/v1/accepted-terms`) | Aceptación de T&C |

**Payloads** (interfaces): `IPayloadToUpdateProfile`, `IPayloadToUpdateProfileAccountMs`, `IPayloadToUpdateProfileInBff`, `IPayloadToAddIdentification`.

---

## Flujo principal

```
1. El shell retail monta el MFE en /profile/sky-my-profile
2. accountMs.client + clientsUserProfile.client → carga datos del perfil
3. Usuario edita datos (MyProfileForm) — teléfono con vue-tel-input
4. Guarda → loginBff.client / accountMs.client (update)
5. termsAndConditions.client → registra aceptación de T&C
```

---

## Setup local

```bash
npm install
npm run serve
```

---

## Notas especiales

- Actualiza el perfil en **dos backends** (accounts-ms y sky-login-bff) con payloads distintos — mantiene la cuenta consistente entre ambos.

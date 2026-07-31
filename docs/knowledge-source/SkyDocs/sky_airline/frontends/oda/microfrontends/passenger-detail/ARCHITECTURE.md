# passenger-detail
> Versión: 1.19.0 | Última actualización: 23-04-2026

Micro-frontend Vue 3 para la captura y validación de datos de pasajeros durante el flujo de venta inicial. Soporta flujos retail, corporativo y mercado público. Permite guardar pasajeros frecuentes y se integra con Firebase Auth para identificación de usuarios.

---

## Trazabilidad del documento

- **Generado con**: `map-subsystem`
- **Skill version**: `1.3.0`
- **LLM**: `unknown-session-model`

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue 3.2 + Composition API |
| MFE | single-spa-vue 2.1 |
| Estado | Sin Pinia — manejo local + shared utils |
| UI | Ant Design Vue 4.0 |
| HTTP | Axios 0.21.1 |
| Auth | Firebase 9.23 |
| i18n | vue-i18n 9.2 |
| Validación | Validadores custom (no Vuelidate/Yup) |
| Package name | `@skyairline/passenger-detail-mfe` |

---

## Qué hace

1. Renderiza el formulario de datos de pasajeros (nombre, apellido, email, teléfono, documento, fecha de nacimiento)
2. Valida los datos según el tipo de pasajero (adulto, menor, infante)
3. Guarda los datos en el backend vía API de registry
4. Permite consultar/guardar pasajeros frecuentes (modo corporativo)
5. Integra con Firebase para autenticación de usuario logueado

---

## Estructura principal

```
src/
├── main.js                              # single-spa lifecycle + i18n setup
├── PassengerDetail.vue                  # Root (Suspense wrapper)
├── views/PassengerData.vue              # Vista principal
├── components/
│   ├── organism/passengers/
│   │   ├── PassengerFormRetail.vue      # Formulario flujo retail
│   │   ├── PassengerFormPublicMarket.vue # Formulario mercado público
│   │   ├── usePassengerForm.js          # Composable de formulario
│   │   └── usePassengerData.js          # Composable de datos
│   ├── organism/reservation/
│   │   └── ReservationManagerForm.vue   # Form wrapper con lógica de reserva
│   └── molecules/
│       ├── FrequentPassengerModal.vue   # Modal de pasajero frecuente
│       ├── FFNInfoDrawer.vue            # Drawer info frequent flyer
│       └── DataConfirmationModal.vue    # Confirmación de datos
├── api/
│   ├── business-passengers/index.js     # GET/POST pasajeros frecuentes
│   └── auth-firebase.requests.js       # Firebase auth endpoints
├── services/
│   ├── registry.js                     # updatePassengers (PUT /v1/registry)
│   └── reason_declaration.js           # Declaraciones especiales
└── utils/
    ├── util-bussiness-storage.js       # Detectar si es flujo corporativo
    ├── featureFlags.js                  # Feature flags via ButterCMS
    └── inputValidators.js              # Validadores de campos
```

---

## APIs consumidas

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| PUT | `{VUE_APP_API_SKYAIRLINE_BASE_URI}/v1/registry` | Guardar datos de pasajeros en registry |
| PUT | `{VUE_APP_API_SKYAIRLINE_PUBLIC_MARKET_BASE_URI}/v1/travelers` | Guardar pasajeros (mercado público) |
| GET | `{VUE_APP_API_BUSINESS_PASSENGERS}/frequent-passengers` | Obtener pasajeros frecuentes |
| POST | `{VUE_APP_API_BUSINESS_PASSENGERS}/frequent-passengers` | Registrar pasajero frecuente |
| POST | `{VUE_APP_LOGIN_FIREBASE_API_URL}` | Firebase auth verification |

**Auth**: Headers `Ocp-Apim-Subscription-Key` para Azure API Management.

---

## Variables de entorno

```
VUE_APP_API_SKYAIRLINE_BASE_URI                  # URL base registry API
VUE_APP_API_SKYAIRLINE_SUBSCRIPTION_KEY          # Azure APIM subscription key
VUE_APP_API_SKYAIRLINE_PUBLIC_MARKET_BASE_URI    # URL base mercado público
VUE_APP_API_BUSINESS_PASSENGERS_BASE_URI         # URL base pasajeros frecuentes
VUE_APP_API_BUSINESS_PASSENGERS                  # Path endpoint pasajeros frecuentes
VUE_APP_API_BUSINESS_PASSENGERS_SUBSCRIPTION_KEY # APIM key corporativo
VUE_APP_LOGIN_FIREBASE_API_URL                   # Firebase auth URL
VUE_APP_EVENT_ENV                                # LOCAL | PROD (para eventos)
VUE_APP_CORPORATE_BASE_URI                       # URL base corporativo
VUE_APP_USER_DECLARATION_YES_ID                  # ID de declaración de pasajero
```

---

## Comunicación con otros MFEs

Este MFE no emite CustomEvents directamente. La integración con el flujo se da por:
- **Shared util store** (`@skyairline/util-business-store`): detecta modo corporativo vs retail
- **Shared payment store** (`@skyairline/util-payment-management-store`): estado del pago compartido
- **single-spa props**: recibe props del root config al montarse

---

## Features especiales

- **Dos variantes de formulario**: `PassengerFormRetail` (retail/corporativo) y `PassengerFormPublicMarket` (gobierno)
- **Pasajeros frecuentes**: Solo disponible en modo corporativo — lookup y registro
- **FFN (Frequent Flyer Number)**: Visible/oculto según feature flag de ButterCMS
- **Firebase Auth**: Detecta si el usuario está logueado y pre-llena datos
- **ButterCMS**: Feature flags y contenido dinámico
- **GA4 tracking**: `begin_checkout`, VPV y otros eventos de analytics
- **Validación multi-tipo**: Adultos, menores (2-11), infantes (<2) tienen reglas distintas

---

## Cómo levantar localmente

```bash
npm install
npm run serve
# Corre en http://localhost:8080 por defecto
```

Para usar en conjunto con el resto del flujo, configurar import-map-overrides en el navegador apuntando a `http://localhost:8080/js/app.js`.

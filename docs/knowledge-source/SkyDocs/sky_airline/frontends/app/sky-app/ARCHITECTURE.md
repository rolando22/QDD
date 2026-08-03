# sky-app
> Versión: (app móvil, sin semver npm) | Última actualización: 07-07-2026

**App móvil de SKY Airline** (iOS + Android), construida en React Native. Es el
canal móvil del pasajero: búsqueda y compra de vuelos, gestión de reservas (MMB),
check-in, wallet/billetera, loyalty (SKY+), ancillaries, cambios de vuelo,
devoluciones, perfil y notificaciones. Integra login social (Apple/Google/FB),
push (Firebase), chat (Cognigy), analítica y antifraude (Kount). Sigue Clean
Architecture (domain / infrastructure / presentation).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Es un cliente end-user**: consume los mismos microservicios de Sky que la web (vía HTTP, con `axios` + `axios-retry`)
- **Dominios que consume** (por `infrastructure/services/`): auth, sales, reservations, exchange, refund, loyalty, wallet, ancillaries, shoppingCart, searchFlight, manageMyBooking, order, baggages, citiesRoutes, butter, notifications, myFlights, affectations, profile
- **Integraciones externas**: Firebase (auth, messaging, remote-config, analytics, in-app-messaging, firestore), Apple/Google/Facebook sign-in, Cognigy (chat), Kount (fraude), Clarity, Dynatrace, CodePush (OTA updates)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | React Native + React |
| Lenguaje | TypeScript (311 archivos `.tsx`) |
| Navegación | `@react-navigation/*` (native-stack, bottom-tabs, stack) |
| Estado | Redux (`react-redux`) |
| Storage | MMKV (`react-native-mmkv`), AsyncStorage |
| Forms | `react-hook-form` |
| i18n | `react-i18next` |
| Push / backend móvil | Firebase (`@react-native-firebase/*`) |
| OTA updates | `react-native-code-push` |
| Observabilidad | Dynatrace, Clarity, Reactotron (dev) |
| HTTP | axios + axios-retry |
| App name | SkyAirline / "SKY Airline" (`app.json`) |

---

## Estructura principal (Clean Architecture)

```
src/
├── domain/
│   ├── models/            # entidades de negocio
│   └── ...                # contratos de dominio
├── infrastructure/
│   ├── services/          # clientes HTTP por dominio (sales, auth, wallet, exchange, refund, loyalty, ancillaries, order, reservations, manageMyBooking, searchFlight, shoppingCart, butter, notifications, myFlights, citiesRoutes, baggages, affectations, profile)
│   ├── firebase/ · facebook/    # SDKs externos
│   ├── remote-config/     # feature flags remotos (Firebase Remote Config)
│   ├── analitycs/         # analítica
│   ├── store/             # Redux store
│   ├── data/ · helpers/ · utils/ · interfaces/ · constants/
├── presentation/
│   ├── navigators/        # NavigationService, TabNavigator (bottom tabs)
│   ├── screens/           # pantallas por feature
│   ├── components/        # componentes UI
│   ├── constants/ · assets/
├── hooks/ · theme/ · translations/
```

---

## Features / dominios (por servicios de infraestructura)

| Dominio | Qué cubre |
|---------|-----------|
| `auth` / `account` / `profile` | Login (social + email), registro, perfil |
| `searchFlight` / `sales` / `shoppingCart` | Búsqueda y compra de vuelos |
| `reservations` / `myFlights` / `manageMyBooking` | Gestión de reservas y check-in |
| `exchange` / `affectations` | Cambio de vuelo y afectaciones |
| `refund` | Devoluciones |
| `wallet` | Billetera / medios de pago |
| `loyalty` | SKY+ (programa de fidelización) |
| `ancillaries` / `baggages` | Servicios adicionales y equipaje |
| `notifications` | Push y mensajería |
| `butter` | Contenido dinámico (ButterCMS) |
| `citiesRoutes` | Ciudades y rutas |

---

## Integraciones externas

| SDK / servicio | Uso |
|----------------|-----|
| Firebase Auth / Google / Apple / Facebook | Login social |
| Firebase Messaging | Push notifications |
| Firebase Remote Config | Feature flags remotos |
| Firebase Analytics / In-App Messaging | Analítica y mensajes in-app |
| Cognigy (`react-native-gifted-chat`) | Chat de atención |
| Kount | Antifraude |
| Dynatrace / Clarity | Observabilidad / session replay |
| CodePush | Actualizaciones OTA sin pasar por store |
| PassKit (`react-native-passkit-wallet`) | Boarding pass en wallet del teléfono |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant U as Usuario (móvil)
    participant APP as sky-app (React Native)
    participant FB as Firebase (auth/remote-config)
    participant MS as Microservicios Sky (HTTP)

    U->>APP: abre la app
    APP->>FB: auth + remote-config (feature flags)
    U->>APP: busca vuelo
    APP->>MS: searchFlight / sales (axios)
    U->>APP: compra / check-in / MMB
    APP->>MS: reservations / wallet / order
    MS-->>APP: confirmación
    APP->>U: boarding pass (PassKit) + push (Firebase)
```

---

## Setup local

```bash
npm install
cd ios && pod install && cd ..
npm run ios       # o: npm run android
```

---

## Notas especiales

- **No es un microfrontend ni un microservicio**: es la app nativa. No se monta en single-spa ni se despliega en k8s como los MS; se publica en App Store / Play Store y actualiza vía CodePush.
- Reutiliza la misma capa de microservicios que la web, pero con su propia capa `infrastructure/services` (no comparte código con los MFEs).
- Cantidad grande de dependencias nativas (permissions, calendar, camera/picker, biometría) — requiere `pod install` y build nativo.

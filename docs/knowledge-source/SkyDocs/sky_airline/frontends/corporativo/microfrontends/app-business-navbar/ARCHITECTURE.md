# app-business-navbar
> Versión: 1.8.0 | Última actualización: 14-07-2026

Microfrontend de la **barra de navegación superior del portal Business/Corporativo** de Sky. Además de navegar entre módulos, muestra y gestiona información transversal del usuario/empresa: datos de usuario, **línea de crédito**, saldo de **wallet**, beneficios de **loyalty (Sky Plus)** y cambio de contraseña. Es un MFE `app-business-*` persistente en el shell del portal empresas.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell del portal empresas (single-spa), persistente en todas las vistas.
- **Yo llamo (HTTP)** — vía APIM con subscription keys:
  - `business-client` (`VUE_APP_BUSINESS_BUSINESS_BASEURL`) — empresa
  - `user-client` (`VUE_APP_BUSINESS_USERS_BASEURL`) — datos de usuario
  - `credit-line-client` (`VUE_APP_CREDIT_LINE_BASEURL`) — línea de crédito
  - `wallet-client` — saldo wallet
  - `loyalty-client` (`VUE_APP_BUSINESS_LOYALTY_MEMBER_BASEURL`) — Sky Plus / loyalty
  - `business-login` — sesión
- **Feature flags**: **Unleash** (`ENABLE_LOYALTY`).

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue |
| MFE | **single-spa** (`@skyairline/app-business-navbar`, import-map) |
| HTTP | Axios (un client por servicio en `src/api/`) vía APIM |
| Feature flags | **Unleash** |

---

## Estructura principal

```
src/
├── api/
│   ├── business-client/ · user-client/ · business-login/
│   ├── credit-line-client/    # línea de crédito
│   ├── wallet-client/         # saldo wallet
│   └── loyalty-client/        # Sky Plus
├── components/
│   ├── UserInfoDrawer/        # datos de usuario
│   ├── CreditLine/            # línea de crédito
│   ├── Loyalty/               # Sky Plus (Unleash)
│   └── ChangePasswordDrawer/  # cambio de contraseña
```

---

## Flujo principal

```
1. Shell monta el navbar tras login (app-business-login)
2. Carga datos de usuario/empresa (user-client, business-client)
3. Muestra línea de crédito (credit-line-client) y saldo wallet (wallet-client)
4. Si ENABLE_LOYALTY: muestra beneficios Sky Plus (loyalty-client)
5. Permite cambiar contraseña (ChangePasswordDrawer) y navegar entre módulos
```

---

## Notas especiales

- **Más que navegación**: concentra datos transversales (crédito, wallet, loyalty) — es el componente persistente del portal, no sólo un menú.
- **Loyalty por flag Unleash**: se degrada si `ENABLE_LOYALTY` está off.
- Familia `app-business-*`; comparte APIM/subscription keys con el resto.

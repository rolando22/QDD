# app-retail-wallet
> Versión: 1.5.0 | Última actualización: 14-07-2026

Microfrontend de la **billetera Sky (Travel Bank)** en el canal retail. Muestra al cliente el saldo de su wallet y le permite ejecutar el flujo de **retiro de dinero** a una cuenta bancaria: seleccionar monto, elegir/registrar cuenta bancaria, ver el resumen y **confirmar con validación MFA** (código de seguridad). Es un módulo `single-spa` que se monta dentro del sitio retail del dominio de medios de pago (MDP).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Montado por**: shell retail (single-spa / import-map) del dominio pagos.
- **Yo llamo (HTTP)**:
  - `travel-bank-ms` (`VUE_APP_TRAVEL_BANK_MS_URL`) — cuenta/saldo (`GET /account`) y retiro (`POST /withdrawal`).
  - `mfa-handler-ms` (`VUE_APP_MFA_HANDLER_MS_URL`) — código de seguridad MFA (`POST /security/code`).
  - `wallet-crud-config-il` (`VUE_APP_SKY_WALLET_CRUD_CONFIG_IL_URL`) — configuración de wallet.
  - `payor-refund-bl` (`VUE_APP_PAYOR_REFUND_BL_URL`) — reembolsos/payout.
- **Auth**: Bearer `skyToken` (recibido del shell); subscription keys OACP por servicio.
- **Interacción con el shell**: escucha eventos del contenedor (`addEventListener` en `MainWallet.use.ts` / `SkyDrawer.vue`).

---

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Vue + TypeScript |
| MFE | **single-spa** (`@skyairline/app-retail-wallet`, import-map) |
| Estado | Vuex modular (`store/modules`: main-wallet, withdrawal) |
| HTTP | Axios (`api/wallet.requests.ts`) — Bearer token + OACP subscription keys |
| Router | vue-router (`src/router`) |
| Build | vue-cli-service (`local`/`qa`/`tsts`/…) |

---

## Endpoints consumidos

| Método | Endpoint | Servicio | Uso |
|--------|----------|----------|-----|
| `GET` | `/account` | travel-bank-ms | Saldo/cuenta de la billetera |
| `POST` | `/withdrawal` | travel-bank-ms | Ejecutar retiro a cuenta bancaria |
| `POST` | `/security/code` | mfa-handler-ms | Validación MFA del retiro |

---

## Variables de entorno

```
VUE_APP_TRAVEL_BANK_MS_URL              # saldo + retiro
VUE_APP_MFA_HANDLER_MS_URL              # MFA
VUE_APP_MFA_HANDLER_MS_OACP_SUBSCRIPTION_KEY
VUE_APP_SKY_WALLET_CRUD_CONFIG_IL_URL   # config de wallet
VUE_APP_PAYOR_REFUND_BL_URL             # payout/refund
VUE_APP_OACP_SUBSCRIPTION_KEY / VUE_APP_PAYOUT_OACP_SUBSCRIPTION_KEY
```

---

## Estructura principal

```
src/
├── api/
│   ├── wallet.requests.ts    # GET /account, POST /withdrawal, POST /security/code
│   └── wallet-crud-config.ts
├── store/modules/            # main-wallet.ts, withdrawal.ts
├── views/                    # MainWallet (+ MainWallet.use.ts, escucha eventos del shell)
├── components/               # main-wallet, withdrawal-amount, bank-account, withdrawal-summary, confirmation-withdrawal, generals (SkyDrawer)
├── interfaces/               # banks, mfa, props, sky-enum
└── router/ · lang/ · scss/
```

---

## Flujo principal (retiro con MFA)

```
1. El shell monta el MFE y provee skyToken
2. MainWallet carga saldo → GET /account (travel-bank-ms)
3. Usuario inicia retiro → elige monto (withdrawal-amount) y cuenta bancaria (bank-account)
4. Revisa resumen (withdrawal-summary) → confirma
5. Se solicita código MFA → POST /security/code (mfa-handler-ms)
6. Confirmación → POST /withdrawal (travel-bank-ms) → confirmation-withdrawal
```

---

## Notas especiales

- **Foco en retiro (payout), no sólo consulta**: el corazón del MFE es el flujo de withdrawal con MFA, no un listado de movimientos. La descripción previa ("saldo, movimientos, giftcards") era imprecisa.
- **Config por shell + `.env`**: token del shell; URLs y subscription keys OACP en `.env.{mode}`.
- Dominio MDP; se apoya en `travel-bank-ms` (Travel Bank), `mfa-handler-ms`, `payor-refund-bl`.

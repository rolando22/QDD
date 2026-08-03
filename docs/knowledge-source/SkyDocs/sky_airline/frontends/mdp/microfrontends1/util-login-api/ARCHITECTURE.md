# util-login-api
> Versión: 1.4.1 | Última actualización: 07-07-2026

**Librería/SDK de login** (utility single-spa) que centraliza los clientes HTTP de
autenticación e identidad del portal. Expone, como módulo compartido, las llamadas
a login-bff, Firebase Auth, accounts, perfil de usuario y términos, además de la
configuración remota (feature flags desde ButterCMS). Los MFEs de login/registro y
otros la importan para no reimplementar la capa de auth.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: `app-sky-login`, `app-sky-registeraccount`, `app-retail-account-profile` y otros MFEs que hacen auth
- **Llamo a** (vía `api/`): `login-bff`, Firebase Auth, accounts, perfil de usuario, términos y condiciones
- **Config remota**: ButterCMS (feature flags de login/registro — mismo `loadRemoteConfiguration` que reusa el shell `retail`)

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Empaquetado | single-spa utility (`ts-config-single-spa`, `webpack-config-single-spa-ts`) |
| HTTP | Axios |
| Package name | `@skyairline/util-login-api` |

---

## Estructura principal

```
src/
├── skyairline-util-login-api.ts     # entrypoint del módulo
├── config/
│   ├── config.ts · index.ts          # configuración remota (ButterCMS)
├── api/
│   ├── login-bff.client.ts           # sky-login-bff
│   ├── auth-firebase.client.ts       # Firebase Auth
│   ├── account.client.ts             # accounts
│   ├── clients-user-profile.client.ts# perfil de usuario
│   ├── sky-terms.client.ts           # términos y condiciones
│   └── firebase.client.ts
└── helpers/login
```

---

## Clientes / endpoints

| Cliente | Endpoints (parcial) | Uso |
|---------|---------------------|-----|
| `login-bff.client` | `/authenticate`, `/auth`, `/auth-qa` | Login vía `sky-login-bff` |
| `auth-firebase.client` | `/auth-firebase` | Firebase Auth |
| `account.client` | `/account` | Cuentas |
| `clients-user-profile.client` | perfil | Datos de perfil |
| `sky-terms.client` | términos | T&C |

---

## Flujo principal

```
1. Un MFE de login importa @skyairline/util-login-api
2. config → carga feature flags remotos (ButterCMS): enableNewLoginFlow / enableNewRegistryFlow
3. api/login-bff.client → autentica (sky-login-bff)
4. auth-firebase / account / profile → completan la identidad
5. El MFE consume una API de auth uniforme
```

---

## Setup local

```bash
npm install
npm run build
```

---

## Notas especiales

- Es la **capa de auth compartida del frontend**: evita que cada MFE reimplemente los clientes de login/identidad.
- Su `loadRemoteConfiguration` (ButterCMS) es la misma lógica que el shell `retail` "mirror" para decidir el flujo de login/registro.
- Complementa a `util-auth-store` (estado del token) — este provee las **llamadas**, aquel el **estado**.

# lib-auth
> Versión: 4.4.0 | Última actualización: 07-07-2026

**Librería de autenticación/autorización** compartida por todos los
microservicios NestJS de Sky (`@skyairline/lib-auth`). Provee los guards,
decoradores y middlewares que protegen los endpoints: validación de token Sky,
autorización por scopes y roles, autenticación por API key y por Microsoft
Entra ID (Azure AD). Es la pieza transversal de seguridad del backend — cada MS
la importa para declarar `@Scopes(...)` / `@Roles(...)` en sus controllers.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: prácticamente todos los microservicios NestJS (`accounts-ms`, `payout-refund-bl`, `chatbot-bl`, `incentives-engine`, `wallet-*`, etc. — vía `@Scopes` / guards)
- **Llamo a**: el servicio de autorización cloud de Sky (HTTP — valida token y resuelve scopes/roles)
- **No tiene estado propio**: es una librería, no un servicio desplegable

---

## Stack

- Runtime: NestJS lib (`@nestjs/common`, `@nestjs/core`, `@nestjs/axios`)
- Cache: `@nestjs/cache-manager` (cachea respuestas de autorización)
- HTTP: axios
- Testing: `@suites/di.nestjs`
- Package name: `@skyairline/lib-auth`

---

## Estructura principal

```
src/main/
├── index.ts                          # barrel → export * from './auth-cloud-authorization'
└── auth-cloud-authorization/
    ├── index.ts
    └── main/
        ├── guard/
        │   ├── auth.guard.ts          # guard base (token Sky)
        │   ├── auth-sky.guard.ts      # autorización Sky (scopes/roles)
        │   ├── authKey.guard.ts       # autenticación por API key
        │   └── entraId.guard.ts       # autenticación Microsoft Entra ID (Azure AD)
        ├── middleware/
        │   ├── auth.middleware.ts · auth-sky.middleware.ts
        │   ├── auth-key.middleware.ts · entraId.middleware.ts
        ├── decorator/
        │   ├── scopes.decorator.ts     # @Scopes('read:xxx')
        │   └── roles.decorator.ts      # @Roles(...)
        ├── get/  · post/               # llamadas al authorization service (GET/POST)
        ├── interface/                  # jwt-payload, session-data, session-data-sky
        └── dto/                        # request/response de autorización
```

---

## Qué exporta (API pública)

| Export | Tipo | Uso en los MS |
|--------|------|---------------|
| `@Scopes(...)` | Decorator | Declara el scope requerido por un endpoint (ej: `@Scopes('write:refund-automatic')`) |
| `@Roles(...)` | Decorator | Declara roles requeridos |
| `AuthGuard` / `AuthSkyGuard` | Guard | Valida token Sky y autoriza por scope/rol |
| `AuthKeyGuard` | Guard | Autenticación por API key (servicio-a-servicio) |
| `EntraIdGuard` | Guard | Autenticación con Microsoft Entra ID (backoffice/interno) |
| Middlewares | Middleware | Variantes middleware de los guards |
| Interfaces / DTOs | Types | `JwtPayload`, `SessionData`, `SessionDataSky`, request/response de autorización |

---

## Modos de autenticación soportados

| Modo | Guard | Caso de uso |
|------|-------|-------------|
| Token Sky | `AuthSkyGuard` + `@Scopes` | Requests de usuario desde portales/app (JWT Sky) |
| API Key | `AuthKeyGuard` | Comunicación servicio-a-servicio |
| Entra ID (Azure AD) | `EntraIdGuard` | Usuarios internos / backoffice corporativo |

---

## Flujo principal

```mermaid
sequenceDiagram
    participant C as Cliente
    participant MS as Microservicio (usa lib-auth)
    participant G as AuthSkyGuard (lib-auth)
    participant AUTH as Authorization Service (cloud)
    participant CACHE as Cache

    C->>MS: request con token + endpoint @Scopes('read:xxx')
    MS->>G: intercepta (canActivate)
    G->>CACHE: ¿autorización cacheada?
    alt no cacheada
        G->>AUTH: valida token + resuelve scopes/roles
        AUTH-->>G: session-data (scopes)
        G->>CACHE: guarda
    end
    G->>G: ¿el scope requerido está presente?
    alt autorizado
        G-->>MS: continúa → handler
    else
        G-->>C: 403 Forbidden
    end
```

---

## Setup local

```bash
npm install
npm run build
npm test
```

---

## Notas especiales

- **Alto impacto transversal**: un cambio de comportamiento en un guard afecta la seguridad de todos los MS que la consumen. Versionar con semver estricto.
- Cachea las resoluciones de autorización (`cache-manager`) para no pegarle al authorization service en cada request.
- Soporta migración progresiva a **Entra ID** (Azure AD) conviviendo con el token Sky clásico.

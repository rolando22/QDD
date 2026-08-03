# is-cms-app
> Versión: 1.0.0 | Última actualización: 07-07-2026

**CMS de administración interno** de Sky, construido con **Payload CMS** sobre
Next.js. Su función principal hoy es ser el **panel de gestión de Feature Flags**:
permite a los equipos crear/editar flags con reglas de activación por mercado,
etapa y canal, y expone una API (SDK) para que los frontends/servicios evalúen
qué flags están activos según su contexto. Incluye auditoría de cambios y login
con Microsoft Entra ID. Es un stack distinto al resto (Payload/Next, no NestJS).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me usan** (admin): equipos internos vía el panel Payload (`/admin`), autenticados con Microsoft Entra ID
- **Me consumen** (SDK): frontends/servicios que evalúan feature flags vía los endpoints `feature-flags/sdk-*` (con API key)
- **No llama a otros MS**: es autocontenido (su única dependencia es MongoDB)
- **Relación**: es la fuente de verdad de feature flags — reemplaza/centraliza los flags que antes vivían en ButterCMS/Unleash para los consumidores que migren a este SDK

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Next.js (App Router) |
| CMS / admin | Payload CMS (`payload`, `@payloadcms/ui`, `@payloadcms/next`) |
| Base de datos | MongoDB (`@payloadcms/db-mongodb`, `DATABASE_URI`) |
| Editor de contenido | Lexical (`@payloadcms/richtext-lexical`) |
| Auth | `payload-auth-plugin` + **Microsoft Entra ID** (OAuth) + API key por usuario |
| Imágenes | sharp |
| Tests | Vitest + Playwright + Testing Library |
| Package name | `is-cms-app` |
| Puerto | 3000 (`NEXT_PUBLIC_SERVER_URL`) |

---

## Colecciones Payload (`payload.config.ts`)

| Colección | Slug | Rol |
|-----------|------|-----|
| `Users` | `users` | Usuarios admin (auth con API key: `useAPIKey: true`) |
| `Accounts` | `accounts` | Cuentas OAuth vinculadas (Entra ID); borra linked accounts al eliminar user |
| `FeatureFlag` | `feature-flags` | **Núcleo**: definición y reglas de los feature flags |
| `AuditLogs` | `audit-logs` | Auditoría de cambios (action, targetCollection, targetName, targetId, user) |

---

## Feature Flags — modelo

Campos principales de la colección `feature-flags`:

| Campo | Tipo | Uso |
|-------|------|-----|
| `name` | text | **Feature Flag Key** (identificador consumido por el SDK) |
| `label` | text | Nombre legible |
| `description` | textarea | Descripción |
| `isActive` | checkbox | Activo/inactivo (master switch) |
| `activationDate` | date | Fecha desde la cual aplica |
| `activationRules` | array | Reglas de segmentación: `homeMarkets[]`, `stage[]`, `channel[]` (valor `ALL` = todos) |

**Dimensiones de segmentación:**
- `homeMarket`: `ALL`, `CL`, `PE`, `AR`, `BR`, `US`, `PR`(otros)
- `stage`: `ALL`, `initial-sale`, `mmb`, `checkin`, `operaciones`, `otros`
- `channel`: `ALL`, `B2C`, `B2B`, `Agencias`, `MobileApp`

**Lógica de evaluación (`evaluateFlag`)** — un flag está ON para un contexto si:
1. `isActive === true`, **y**
2. se alcanzó `activationDate`, **y**
3. el contexto (`homeMarket`/`stage`/`channel`) matchea alguna `activationRule` (o la regla es `ALL`).

**Hooks:** `afterChange` y `afterDelete` registran automáticamente cada cambio en `audit-logs` (create/update/delete con usuario).

---

## API (SDK de evaluación)

Endpoints custom sobre la colección `feature-flags` (base: `/api/feature-flags`). Todos toman el contexto de evaluación de query params (`homeMarket`, `stage`, `channel`, `activationDate`):

| Método | Path | Descripción |
|--------|------|-------------|
| `GET` | `/feature-flags/sdk-payload` | Todos los flags como objeto `{ [name]: evaluación }` (map por key) |
| `GET` | `/feature-flags/sdk-list` | Todos los flags como lista (array de `transformFlag`) |
| `GET` | `/feature-flags/:name` | Un flag puntual por su `name` (400 si falta el parámetro) |

Además, Payload expone su REST/GraphQL estándar:
- `/api/[...slug]` (REST de Payload), `/api/graphql`, `/api/graphql-playground`
- `/admin` (panel de administración)

**Healthchecks** (Next routes): `GET /health`, `GET /ready`, `GET /live` → `{ status: 'UP' }`.

---

## Autenticación

| Mecanismo | Uso |
|-----------|-----|
| Microsoft Entra ID (OAuth) | Login del panel admin (`payload-auth-plugin` + `MicrosoftEntraAuthProvider`), auto-signup habilitado |
| API Key (por usuario) | Consumo del SDK de flags por servicios (`Users.auth.useAPIKey`, hook `api-key`) |

Config Entra: `ENTRA_CLIENT_ID`, `ENTRA_CLIENT_SECRET`, `ENTRA_TENANT_ID`. Redirects: éxito → `/admin/collections`, error → `/admin/auth/signin`.

---

## Flujo principal

```mermaid
sequenceDiagram
    participant ADM as Equipo interno
    participant CMS as is-cms-app (Payload/Next)
    participant DB as MongoDB
    participant AUD as audit-logs
    participant SVC as Frontend / servicio (SDK)

    ADM->>CMS: login (Microsoft Entra ID) → /admin
    ADM->>CMS: crea/edita Feature Flag (reglas por market/stage/channel)
    CMS->>DB: guarda flag
    CMS->>AUD: afterChange → registra auditoría
    SVC->>CMS: GET /api/feature-flags/sdk-payload?homeMarket=CL&stage=mmb&channel=B2C (API key)
    CMS->>DB: lee flags
    CMS->>CMS: evaluateFlag(context) por cada flag
    CMS-->>SVC: { [flagKey]: isActive } evaluado para el contexto
```

---

## Setup local

```bash
npm install
npm run dev        # Next.js + Payload admin en :3000/admin
npm test           # vitest
npx playwright test
```

Variables clave: `DATABASE_URI`, `PAYLOAD_SECRET`, `NEXT_PUBLIC_SERVER_URL`, `ENTRA_CLIENT_ID/SECRET/TENANT_ID`.

---

## Notas especiales

- **Stack atípico en el ecosistema**: es el único (o de los pocos) construido con Payload CMS + Next.js en vez de NestJS. No sigue la Clean Architecture `src/microservice/` del resto.
- El repo vive bajo `integraciones/microservicio/shared/` pero funciona más como una **app CMS/admin** que como un microservicio de negocio.
- La auditoría es automática vía hooks de Payload — todo cambio de flag queda trazado con usuario.
- Los tipos se autogeneran en `payload-types.ts` a partir del schema de colecciones.

# is-cms-app
> Versión: 1.1.0 + `[Unreleased]` VC-1733 | Última actualización: 12-08-2026

**CMS de administración interno** de Sky, construido con **Payload CMS** sobre
Next.js. Su función principal hoy es ser el **panel de gestión de Feature Flags**:
permite a los equipos crear/editar flags con reglas de activación por mercado y
canal, y expone una API (SDK) para que los frontends/servicios evalúen qué flags
están activos según su contexto. Incluye auditoría de cambios y login con
Microsoft Entra ID. Es un stack distinto al resto (Payload/Next, no NestJS).

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `2.0.0`
- **LLM**: `claude-opus-5`
- **Commit analizado**: `d1254114` (main; último tag `v1.1.0`, VC-1733 aún sin taggear)
- **Estado de despliegue verificado por HTTP**: 12-08-2026

---

## ⚠️ Contrato en transición (VC-1733)

El contrato de reglas cambió en main y **está desplegado solo en QA**. Stage y
Producción corren todavía un build anterior a `v1.1.0`. Cualquier consumidor o
documento que asuma un único contrato está equivocado hoy.

| Entorno | Build | Evidencia (probe HTTP 12-08-2026) |
|---------|-------|-----------------------------------|
| **QA** | main con VC-1733 | `/dimensions` → 200 con opciones; `/` → array; `/batch` → mapa; `/sdk-list` y `/sdk-payload` → fallback `:name` |
| **Stage** | anterior a `v1.1.0` | `/sdk-list` → array; `/dimensions` → fallback `:name`; `/` → objeto REST estándar de Payload |
| **Producción** | anterior a `v1.1.0` | idéntico a Stage |
| **TSTS** | ⚠️ **caído** | toda ruta responde `{"message":"There was an error initializing Payload"}` |

**Truco de diagnóstico**: como un path desconocido cae en el handler `/:name` y
devuelve `200` con `{name:'<path>', isActive:false}`, se puede identificar el
build de un entorno pidiendo `/api/feature-flags/dimensions` y mirando si
responde el catálogo o el objeto de flag inexistente.

---

## Posición en el sistema

- **Me usan** (admin): equipos internos vía el panel Payload (`/admin`), autenticados con Microsoft Entra ID
- **Me consumen** (SDK): `util-sale-core` (librería compartida de los MFE de venta) vía **API Management**, no contra el host directo
- **Consumidor configurado sin uso confirmado**: `seats-availability-bl` tiene la key `feature_flags_cms` apuntando a este servicio en los YAML de qa/stage/production, pero **no se encontró código que la lea** en su `src/` — ver *Problemas detectados*
- **No llama a otros MS**: es autocontenido (su única dependencia es MongoDB)
- **Relación**: es la fuente de verdad de feature flags — reemplaza/centraliza los flags que antes vivían en ButterCMS/Unleash para los consumidores que migren a este SDK
- **Hermanos de stack**: `flight-cms-app` y `business-cms-app` son la misma arquitectura Payload+Next+Mongo con otro propósito de contenido

---

## Visualización Obsidian

- **Nodo sugerido**: `is-cms-app`
- **Tipo de nodo**: `microservice` (app CMS/admin autocontenida)
- **Flujos donde participa**: `feature-flags-evaluation`, transversal a venta inicial, MMB y check-in
- **Mapa recomendado**: `SkyWorkflow/04-mapas/flujos/Flow - shared - feature-flags.md`

---

## Stack

| Componente | Tecnología |
|------------|-----------|
| Framework | Next.js 15.4.11 (App Router) |
| CMS / admin | Payload CMS ^3.80 (`payload`, `@payloadcms/ui`, `@payloadcms/next`) |
| Base de datos | MongoDB (`@payloadcms/db-mongodb`, `DATABASE_URI`) |
| Editor de contenido | Lexical (`@payloadcms/richtext-lexical`) |
| Auth | `payload-auth-plugin` ^0.7.6 + **Microsoft Entra ID** (OAuth) + API key por usuario |
| React | 19.2.1 |
| Imágenes | sharp 0.34.2 |
| Tests | Vitest 3.2.3 (int) + Playwright 1.56.1 (e2e) + Testing Library |
| Package manager | **npm** — único lockfile es `package-lock.json` y el `Dockerfile` resuelve a `npm ci` / `npm run build`. `package.json` declara `packageManager: pnpm@10.33.0` y `engines.pnpm`, pero es metadata heredada del scaffold de Payload: no hay `pnpm-lock.yaml` (Node ^18.20.2 \|\| >=20.9.0) |
| Package name | `is-cms-app` |
| Puerto | 3000 (`NEXT_PUBLIC_SERVER_URL`) |

---

## URLs por entorno

| Entorno | Host directo (panel + API) | Base URI vía API Management |
|---------|---------------------------|-----------------------------|
| QA | `https://is-cms-app-qa.skyairline.com` | `https://dev-api.skyairline.com/is-cms/api` |
| TSTS | `https://is-cms-app-tsts.skyairline.com` | `https://tsts-api.skyairline.com/is-cms/api` |
| Stage | `https://is-cms-app-stage.skyairline.com` | `https://stage-api.skyairline.com/is-cms/api` |
| Producción | `https://is-cms-app.skyairline.com` | `https://api.skyairline.com/is-cms/api` |

Host directo: `.env.qa|tsts|stage|prod` (`NEXT_PUBLIC_PAYLOAD_AUTH_URL`) y `configuration-*-k8s/seats-availability-bl-*.yml` (`feature_flags_cms`).
APIM: `util-sale-core/.env.*` (`VUE_APP_API_FEATURE_FLAGS_BASE_URI`). Los consumidores frontend van por APIM con header `Ocp-Apim-Subscription-Key`.

---

## Colecciones Payload (`src/payload.config.ts`)

| Colección | Slug | Rol |
|-----------|------|-----|
| `Users` | `users` | Usuarios admin (auth con API key: `useAPIKey: true`). `access.create: false` — no se crean desde el panel, entran por auto-signup OAuth |
| `Accounts` | `accounts` | Cuentas OAuth vinculadas (Entra ID). `afterChange` copia el `name` del provider al user si estaba vacío; borra linked accounts al eliminar user |
| `FeatureFlag` | `feature-flags` | **Núcleo**: definición y reglas de los feature flags |
| `AuditLogs` | `audit-logs` | Auditoría inmutable (`create/update/delete` deshabilitados por `access`) |

---

## Feature Flags — modelo

Campos de la colección `feature-flags` (`src/collections/feature-flags/feature-flag.ts`):

| Campo | Tipo | Requerido | Uso |
|-------|------|-----------|-----|
| `name` | text (unique) | Sí | **Feature Flag Key** consumida por el SDK. Sidebar |
| `label` | text | No | Nombre legible; cae a `name` si está vacío |
| `description` | textarea | **Sí** | Descripción del comportamiento controlado |
| `isActive` | checkbox | — | Master switch, `defaultValue: false`. Sidebar |
| `activationDate` | date (dayAndTime) | No | Fecha desde la cual aplica. Sidebar |
| `activationRules` | array | No | Reglas de segmentación: `homeMarkets[]`, `channel[]` |
| `metadata` | json | No | Contenedor dinámico libre devuelto al consumidor |
| `createdBy` / `updatedBy` | relationship → `users` | Auto | Read-only, seteados en `beforeChange`. Sidebar |

**Dimensiones de segmentación (contrato VC-1733):**
- `homeMarkets`: `ALL`, `CL`, `PE`, `AR`, `BR`, `US`, `PR` (etiqueta "Otros")
- `channel`: `ALL`, `Retail`, `APP` (etiqueta "App"), `Corporate`, `StatePortal`, `publicMarket` (etiqueta "Public Market")

**Contrato anterior (aún vivo en Stage y Producción):**
- `stage`: `ALL`, `initial-sale`, `mmb`, `checkin`, `operaciones`, `otros`
- `channel`: `ALL`, `B2C`, `B2B`, `Agencias`, `MobileApp`
- Mapeo declarado en el changelog: `B2C`→`Retail`, `MobileApp`→`APP`, `B2B`→`Corporate`. **`Agencias` no tiene equivalente definido.**

**Lógica de evaluación (`evaluateFlag`)** — un flag está ON para un contexto si:
1. `isActive === true`, **y**
2. se alcanzó `activationDate` — se compara contra la `activationDate` que manda el cliente, o `Date.now()` si no viene; sin fecha configurada, pasa, **y**
3. el contexto matchea **alguna** `activationRule`.

**Semántica del matching** (`matchesRuleDimension`) — no obvia y es la fuente típica de errores:
- Dimensión vacía, sin valores, o con `ALL` → **comodín, matchea todo**
- Sin `activationRules` → **el flag aplica a todos los contextos**, no a ninguno
- Dentro de una regla las dimensiones son **AND**; entre reglas es **OR** (`rules.some`)
- La comparación es **case-insensitive** y trimmeada
- Si la regla restringe una dimensión y el contexto no la manda → **no matchea**

**Compatibilidad legacy**: `normalizeActivationRule` acepta `homeMarket` (singular, string) además de `homeMarkets[]`, y `metadata` cae a `meta`. **Ya no lee `rule.stage`**: los valores de `stage` que sigan guardados en Mongo se ignoran silenciosamente y no aparecen en las respuestas.

**Hooks:** `afterChange` y `afterDelete` registran cada cambio en `audit-logs` (`CREATE`/`UPDATE`/`DELETE` con usuario) y loguean vía `payload.logger`. Ambos están envueltos en `try/catch`: **si la auditoría falla, la operación sobre el flag igual se completa**.

---

## API (SDK de evaluación)

Endpoints custom sobre la colección `feature-flags` (base: `/api/feature-flags`). El contexto sale de los query params (`homeMarket`, `channel`, `activationDate`) vía `getEvaluationContext`.

### Contrato actual (main / QA)

| Método | Path | Auth | Descripción |
|--------|------|------|-------------|
| `GET` | `/api/feature-flags` | Pública | Todos los flags como **array** de `transformFlag` |
| `GET` | `/api/feature-flags/batch` | Pública | Todos los flags como **mapa** `{ [name]: transformFlag }`. Acepta `?names=a,b,c` → filtra con `where: { name: { in: [...] } }` |
| `GET` | `/api/feature-flags/dimensions` | Pública | Catálogo de valores válidos: `{ homeMarket: [...], channel: [...] }`. Cache `s-maxage=300` |
| `GET` | `/api/feature-flags/:name` | Pública | Un flag puntual, shape reducido (`formatFeatureFlagResponse`) |
| `GET` | `/api/feature-flags/:name/history` | **Sesión requerida** | Últimos 100 `audit-logs` del flag (`action`, `user`, `createdAt`), `sort: -createdAt`. Sin `req.user` → **401** |

### Historial de renombres (dos breaking changes seguidos)

| Versión | `/sdk-list` | `/sdk-payload` | `/` (array) | `/batch` (mapa) |
|---------|-------------|----------------|-------------|-----------------|
| `v1.0.0` | array | mapa | REST estándar Payload | ✗ |
| `v1.1.0` (VC-1625) | ✗ | mapa | array | ✗ |
| main (VC-1733) | ✗ | ✗ | array | mapa |

**Shape de `transformFlag`** (`/` y `/batch`):
```json
{ "name": "...", "label": "...", "description": "...", "isActive": true,
  "activationDate": "...|null", "activationRules": [...], "metadata": {} }
```

**Shape de `/:name`** (reducido): `{ name, label, isActive, metadata }`.

**Comportamientos a tener en cuenta:**
- `access.read: () => true` → **los flags se leen sin autenticación**. La API key solo aplica al REST estándar de Payload y a las mutaciones.
- Un path desconocido cae en `/:name` y devuelve **200** con `{ name, label, isActive: false, metadata: {}, updatedBy: null }`, **no 404**. Esto convierte cada endpoint eliminado en una falla silenciosa para su consumidor.
- Los endpoints de listado devuelven `Cache-Control: public, s-maxage=60, stale-while-revalidate=120`; `/dimensions` usa `s-maxage=300`.
- `limit: 1000` fijo en los listados: más de 1000 flags truncaría la respuesta en silencio.
- `sort: '-updatedAt'` en los listados; el panel usa `defaultSort: 'updatedAt'`.

Además, Payload expone su REST/GraphQL estándar:
- `/api/[...slug]` (REST de Payload), `/api/graphql`, `/api/graphql-playground`
- `/admin` (panel de administración)

**Healthchecks** (Next routes): `GET /health`, `GET /ready`, `GET /live` → `{ status: 'UP', checks: [] }`.

---

## Autenticación

| Mecanismo | Uso |
|-----------|-----|
| Microsoft Entra ID (OAuth) | Login del panel admin (`payload-auth-plugin` + `MicrosoftEntraAuthProvider`), `allowOAuthAutoSignUp: true`, `skip_email_verification: true` |
| API Key (por usuario) | `Users.auth.useAPIKey`. Un `beforeChange` **lanza error si se intenta cambiar una apiKey ya existente** |

Config Entra: `ENTRA_CLIENT_ID`, `ENTRA_CLIENT_SECRET`, `ENTRA_TENANT_ID`.
Redirects: éxito → `/admin/collections`, error → `/admin/auth/signin`.
El botón "Signin with Microsoft Entra" se inyecta con `admin.components.afterLogin` (`src/components/AfterLogin`).

**Access control por colección:**

| Colección | read | create | update | delete |
|-----------|------|--------|--------|--------|
| `feature-flags` | **pública** | logueado | logueado | logueado |
| `audit-logs` | logueado | ✗ | ✗ | ✗ |
| `users` | — | ✗ (solo auto-signup) | — | — |

`/:name/history` es el único endpoint custom que exige sesión.

---

## Base de datos MongoDB

| Colección | Campos principales | Notas |
|-----------|--------------------|-------|
| `feature-flags` | `name` (unique), `label`, `description`, `isActive`, `activationDate`, `activationRules[]`, `metadata`, `createdBy`, `updatedBy` | Núcleo del servicio |
| `audit-logs` | `action`, `targetCollection`, `targetName`, `targetId`, `user` | Solo escrito por hooks, inmutable desde la API |
| `users` | `email`, `name`, `apiKey` | Gestionada por `payload-auth-plugin` |
| `accounts` | vínculo user ↔ provider OAuth | Gestionada por `payload-auth-plugin` |

Conexión: `DATABASE_URI`. Cada entorno es una base independiente — **un flag creado en QA no existe en producción**.

---

## Variables de entorno

```
DATABASE_URI                    # connection string de MongoDB
PAYLOAD_SECRET                  # secreto de Payload
NEXT_PUBLIC_SERVER_URL          # serverURL (default http://localhost:3000)
PAYLOAD_AUTH_SECRET             # secreto del auth plugin
NEXT_PUBLIC_PAYLOAD_AUTH_URL    # obligatoria para el SSO de Entra ID
ENTRA_CLIENT_ID                 # OAuth Microsoft Entra
ENTRA_CLIENT_SECRET
ENTRA_TENANT_ID
```

---

## Flujo principal

```mermaid
sequenceDiagram
    participant ADM as Equipo interno
    participant CMS as is-cms-app (Payload/Next)
    participant DB as MongoDB
    participant AUD as audit-logs
    participant APIM as API Management
    participant SVC as util-sale-core (MFE shell)

    ADM->>CMS: login (Microsoft Entra ID) → /admin
    ADM->>CMS: crea/edita Feature Flag (reglas por homeMarket/channel)
    CMS->>DB: guarda flag (beforeChange setea createdBy/updatedBy)
    CMS->>AUD: afterChange → registra auditoría (best-effort)
    SVC->>APIM: GET /is-cms/api/feature-flags?homeMarket=CL&channel=Retail
    APIM->>CMS: proxy (Ocp-Apim-Subscription-Key)
    CMS->>DB: lee flags (limit 1000, sort -updatedAt)
    CMS->>CMS: evaluateFlag(context) por cada flag
    CMS-->>SVC: [ { name, isActive, metadata, ... } ] evaluado para el contexto
```

---

## Setup local

```bash
npm ci
npm run dev             # Next.js + Payload admin en :3000/admin
npm run test:int        # vitest
npm run generate:types  # regenera src/payload-types.ts
```

> ⚠️ Los scripts `test` y `test:e2e` de `package.json` invocan `pnpm run` / `pnpm exec`
> internamente, así que fallan bajo npm si pnpm no está instalado. Para e2e usar
> `npx playwright test` hasta que se limpien esos scripts.

Tests: `tests/int/api.int.spec.ts`, `tests/int/feature-flags.int.spec.ts`,
`tests/int/feature-flags-endpoint.int.spec.ts` (ampliado en VC-1733), `tests/e2e/frontend.e2e.spec.ts`.

CI: `.gitlab-ci.yml` incluye el template `sky-infra/microservicios/ci-templates-mb` sobre `node:22-alpine`, pero **`unit_test` y `upload-report-coverage` están sobrescritos con `echo "Skipping"`** — los tests no corren en el pipeline.

---

## Notas especiales

- **Stack atípico en el ecosistema**: Payload CMS + Next.js en vez de NestJS. No sigue la Clean Architecture `src/microservice/` del resto.
- El repo vive bajo `integraciones/microservicio/shared/` pero funciona como una **app CMS/admin**, no como microservicio de negocio.
- La auditoría es automática vía hooks de Payload, pero **no es garantizada**: los hooks capturan sus errores y no revierten la operación.
- Los tipos se autogeneran en `src/payload-types.ts` a partir del schema de colecciones.
- El endpoint `/` de la colección **convive con el REST estándar de Payload** para esa misma ruta; el endpoint custom tiene precedencia, así que la paginación nativa de Payload (`docs`, `totalDocs`, `page`) **no está disponible** en `GET /api/feature-flags`.
- `/dimensions` es la forma correcta de que un consumidor descubra los valores válidos en vez de hardcodearlos, y sirve además para identificar qué build corre un entorno.

---

## Problemas detectados

| Prioridad | Problema | Ubicación | Sugerencia |
|-----------|----------|-----------|------------|
| **Alta** | **Migración de datos pendiente por VC-1733, en dos direcciones.** Al desplegar: (a) los flags con reglas por `stage` **se abren** — la restricción deja de evaluarse y no se reemplaza; (b) los flags con `channel` viejo (`B2C`, `B2B`, `Agencias`, `MobileApp`) **se apagan** para ese canal, porque el contexto ahora llega como `Retail`/`Corporate`/`APP`. Ningún caso produce error visible | `feature-flag.ts` (`normalizeActivationRule`, `doesActivationRuleMatch`) + datos en Mongo de stage/prod | Migrar los documentos antes del deploy y decidir el reemplazo de `Agencias`, que no tiene equivalente |
| **Alta** | `util-sale-core` apunta a `/feature-flags/sdk-list` en los cuatro entornos. Ese path ya no existe desde `v1.1.0`: cae en `/:name` y devuelve **200** con un objeto único en vez de un array — cero flags, sin error. **Verificado 12-08-2026: rompe hoy solo en QA**; Stage y Producción siguen en el build anterior donde `/sdk-list` existe, así que la rotura llega con el próximo deploy | `util-sale-core/.env.qa\|tsts\|stage\|production:11` y `util-sale-core/src/services/featureflags.ts:111` | Actualizar `VUE_APP_API_FEATURE_FLAGS_SDK_LIST_PATH` a `/feature-flags` en los 4 `.env` **antes** de promover el build nuevo |
| **Alta** | `/sdk-payload` fue eliminado en VC-1733 y su reemplazo es `/batch`. Cualquier consumidor que lo use va a fallar del mismo modo silencioso. No se encontró consumidor en el workspace local, pero la búsqueda no cubre repos sin checkout | `feature-flag.ts` (endpoints) | Buscar consumidores de `/sdk-payload` en GitLab antes de desplegar |
| **Alta** | **TSTS caído**: toda ruta responde `{"message":"There was an error initializing Payload"}` (probe 12-08-2026). Probablemente `DATABASE_URI`/`PAYLOAD_SECRET` mal seteados o Mongo inaccesible | entorno TSTS | Revisar configuración y conectividad a Mongo del namespace |
| Media | `seats-availability-bl` tiene `feature_flags_cms` configurado en qa/stage/production pero no se encontró código que lo consuma | `configuration-{qa,stage,production}-k8s/seats-availability-bl-*.yml` | Confirmar si es config muerta y removerla, o si el consumo está en un módulo no versionado localmente |
| Media | El pipeline no ejecuta tests: `unit_test` y `upload-report-coverage` están sobrescritos con `echo "Skipping"` | `.gitlab-ci.yml` | Habilitar `npm run test:int` en CI, sobre todo con dos renombres de endpoint en dos releases |
| Media | **`package.json` declara pnpm pero el repo se maneja con npm.** `packageManager: pnpm@10.33.0` y `engines.pnpm: ^9 \|\| ^10` conviven con `package-lock.json` como único lockfile. Con Corepack activo, `engines.pnpm` puede bloquear comandos npm; y los scripts `test` / `test:e2e` invocan `pnpm run` / `pnpm exec`, así que fallan en un entorno solo-npm | `package.json:16-17,52-63` | Quitar `packageManager`, `engines.pnpm` y el bloque `pnpm`, y reescribir esos dos scripts con `npm run` / `npx` |
| Media | Lectura de flags **sin autenticación** (`access.read: () => true`): cualquiera con la URL ve keys, descripciones, reglas y `metadata` | `feature-flag.ts` (`access.read`) | Evaluar exigir API key o restringir por red; documentar que `metadata`/`description` no deben contener nada sensible |
| Media | Dos renombres incompatibles de endpoints en dos releases consecutivas (`/sdk-list`→`/` en v1.1.0, `/sdk-payload`→`/batch` en VC-1733), sin alias de compatibilidad ni deprecación | `feature-flag.ts` (endpoints) | Mantener alias temporales que respondan el shape viejo mientras migran los consumidores |
| Baja | `limit: 1000` hardcodeado en los listados; superarlo trunca en silencio | endpoints `/` y `/batch` | Paginar o alertar al acercarse al límite |
| Baja | `:name` inexistente devuelve 200 con `isActive:false`: un typo en la key es indistinguible de un flag apagado | endpoint `/:name` | Considerar un campo `found: false` en la respuesta |
| Baja | El `README.md` es el template por defecto de GitLab, sin contenido propio | `README.md` | Reemplazar por descripción real y link a este documento |

# lib-microservice-core
> Versión: 3.3.5 | Última actualización: 07-07-2026

**Librería base (core) de los microservicios NestJS** de Sky
(`@skyairline/lib-microservice-core`). Provee la infraestructura común que todos
los MS reutilizan: bootstrap del microservicio, logger estandarizado,
healthchecks, interceptores de respuesta, cliente de config server, manejo de
cron jobs y "connect-point" (cliente HTTP entre servicios). Es la base sobre la
que se construye cada MS del ecosistema.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me consumen**: casi todos los microservicios NestJS de Sky (junto con `lib-auth`)
- **No tiene estado propio**: es una librería
- **Aporta**: bootstrap, logging, healthchecks, config remota y cron a los MS

---

## Stack

- Runtime: NestJS lib (`@nestjs/common`, `@nestjs/core`, `@nestjs/mongoose`, `@nestjs/schedule`, `@nestjs/swagger`)
- HTTP: axios
- Package name: `@skyairline/lib-microservice-core`

---

## Estructura / módulos exportados

```
src/main/
├── microservice/microservice.core   # bootstrap estándar del MS
├── logger/microservices.logger       # logger estandarizado
├── healthchecks/ (+ controllers)     # endpoints de health/readiness
├── interceptors/                     # interceptores de respuesta (formato uniforme)
├── config-server/                    # cliente de config server (config remota)
├── connect-point/ (+ Client)         # cliente HTTP entre microservicios
├── cron-manager/                     # gestión de cron jobs (@nestjs/schedule)
├── middlewares/
└── types/ (+ response)               # tipos compartidos (MicroserviceResponse, etc.)
```

## API pública (barrel `src/main/index.ts`)

| Export | Qué provee |
|--------|-----------|
| `types` (`MicroserviceResponse`, ...) | Contratos de respuesta uniforme entre MS |
| `HealthcheckModule` | Endpoints de health/readiness |
| `config-server` | Cliente de configuración remota |
| `MicroservicesLogger` | Logger estandarizado |
| `microservice.core` | Bootstrap del microservicio |
| `interceptors` | Interceptores de respuesta |
| `connect-point` + `Client` | Cliente HTTP servicio-a-servicio |
| `cron-manager` | Registro/gestión de cron jobs |

---

## Flujo principal

```
1. Un MS importa lib-microservice-core en su main.ts
2. Usa el bootstrap (microservice.core) para arrancar con logger + interceptores + healthchecks
3. Resuelve su config vía config-server
4. Declara cron jobs con cron-manager
5. Llama a otros MS con connect-point (Client)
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

- **Alto impacto transversal**: junto con `lib-auth`, es la base de todos los MS. Un cambio incompatible afecta a todo el backend. Versionar con semver estricto.
- Complementa a `lib-auth` (seguridad): esta librería cubre el resto de la infraestructura (bootstrap, health, logging, config, cron, HTTP interno).

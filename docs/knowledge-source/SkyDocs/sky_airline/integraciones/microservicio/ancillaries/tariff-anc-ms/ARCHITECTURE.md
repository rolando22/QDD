# tariff-anc-ms
> Versión: 1.0.0 | Última actualización: 07-07-2026

Microservicio del dominio **ancillaries** pensado para gestionar **tarifas de
servicios adicionales** (ancillaries). En su estado actual conserva bastante
scaffold de la plantilla base (auth/user CRUD + jsonplaceholder), con la lógica de
tarifa (`tariff.interactor`) como funcionalidad propia. Documentado según su estado
real.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Dominio**: `integraciones/microservicio/ancillaries`
- **Propósito**: tarifas de servicios adicionales (por nombre + `tariff.interactor`)
- **Estado**: funcionalidad de tarifa mínima; resto es scaffold de plantilla

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) configurado (2 schemas)
- Auth: `@skyairline/lib-auth`, `@nestjs/jwt`
- Puerto contenedor: 3000

> El `package.json` conserva el nombre de plantilla `ms-arquitecturabase-nestjs`.

---

## Use Cases

| Interactor | Descripción |
|-----------|-------------|
| `tariff` | Lógica de tarifa de ancillaries (funcionalidad propia) |
| `register` / `login` / `validate` / `get-user` / `create-user` / `delete-user` / `get-api-user` | Scaffold de la plantilla base |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/v1/auth/login` · `/v1/auth/register` | Auth (scaffold) |
| `GET`  | `/v1/user` | CRUD de usuario (scaffold) |
| `GET`/`POST` | `/v1/home` | Healthcheck |

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

---

## Problemas detectados

| Prioridad | Problema | Ubicación | Sugerencia |
|-----------|----------|-----------|------------|
| Media | Mucho scaffold sin usar (auth/user CRUD, `jsonplaceholder.client`) sobre la funcionalidad real de tarifa | `application-core/*` | Limpiar el scaffold; dejar solo el flujo de tarifa |
| Baja | Package name = plantilla `ms-arquitecturabase-nestjs` | `package.json` | Renombrar a `tariff-anc-ms` |

---

## Notas especiales

- ⚠️ Repo en transición desde la plantilla base; confirmar con el equipo el alcance real de la gestión de tarifas de ancillaries.

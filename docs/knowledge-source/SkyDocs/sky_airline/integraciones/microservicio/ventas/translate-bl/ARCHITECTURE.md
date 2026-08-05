# translate-bl
> Versión: 1.0.0 | Última actualización: 07-07-2026

Repositorio del dominio ventas pensado como capa de negocio de **traducción**,
pero en su estado actual es **mayormente scaffold** de la plantilla base
(`ms-arquitecturabase-nestjs`): expone un CRUD de "user" y un cliente
`jsonplaceholder` de ejemplo, sin lógica de traducción real visible. Documentado
como está para reflejar la realidad del repo.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Dominio**: `integraciones/microservicio/ventas`
- **Propósito previsto**: capa de negocio de traducción (por nombre)
- **Estado**: sin integraciones reales; solo el scaffold + `jsonplaceholder.client`

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) configurado
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

> El `package.json` conserva el nombre de plantilla `ms-arquitecturabase-nestjs`.

---

## Estado actual (scaffold)

| Aspecto | Detalle |
|---------|---------|
| Controllers | `user` (CRUD `v1/user`), `home` (healthcheck) |
| Interactors | `register`, `login`, `validate`, `create-user`, `get-user`, `delete-user`, `get-api-user` (todos de la plantilla) |
| Clientes | `jsonplaceholder.client` (ejemplo) |
| Lógica de traducción | ❌ No implementada |

---

## HTTP API (scaffold)

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/v1/user` · `/v1/user/:id` · `/v1/user/jsonplaceholder/api` | CRUD de usuario (plantilla) |
| `POST` | `/v1/user` | Crear usuario (plantilla) |
| `DELETE` | `/v1/user/:id` | Borrar usuario (plantilla) |
| `GET`  | `/v1/home` | Healthcheck |

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

---

## Notas especiales

- ⚠️ **Repo en estado de plantilla**: el nombre sugiere traducción, pero el código es el scaffold base. Al implementarse la funcionalidad real, re-ejecutar `sky-map-subsystem`.
- Candidato a revisión: confirmar con el equipo si sigue vivo o es un placeholder abandonado.

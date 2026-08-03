# ticket-priority-bl
> Versión: 1.0.0 | Última actualización: 07-07-2026

Capa de negocio para **resolver la prioridad de un ticket/caso**. Expone un
endpoint que, dado un ticket, calcula/obtiene su prioridad (para colas de atención
o SLA), delegando en `ticket-priority-ms`. **Nota:** el repo conserva mucho
scaffold de plantilla (CRUD de usuario + jsonplaceholder); la lógica real de
negocio es acotada.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Me llaman**: flujos de atención/tickets (HTTP `ticket/priority/v1`)
- **Llamo a**: `ticket-priority-ms` (`ticket-priority-ms.client`), `miscellaneus` (`miscellaneus.client`)

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) configurado
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

> El `package.json` conserva el nombre de plantilla `ms-arquitecturabase-nestjs`.

---

## Use Cases

| Interactor | Trigger | Descripción |
|-----------|---------|-------------|
| `get-ticket-priority` | `POST ticket/priority/v1` | Obtiene/calcula la prioridad del ticket |
| `register` / `login` / `validate` / `create-user` / `get-user` / `delete-user` / `get-api-user` | (scaffold) | Casos de la plantilla base (no específicos de tickets) |

---

## HTTP API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `POST` | `/ticket/priority/v1` | Resolver prioridad del ticket |

---

## Dependencias externas (HTTP)

| Servicio | Cliente | Uso |
|----------|---------|-----|
| `ticket-priority-ms` | `ticket-priority-ms.client` | Datos/cálculo de prioridad |
| `miscellaneus` | `miscellaneus.client` | Datos auxiliares |

---

## Flujo principal

```
1. Cliente → POST /ticket/priority/v1 (ticket)
2. get-ticket-priority → consulta ticket-priority-ms
3. Devuelve la prioridad resuelta
```

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

Variables: ver `configuration-qa-k8s/ticket-priority-bl.yml`

---

## Problemas detectados

| Prioridad | Problema | Ubicación | Sugerencia |
|-----------|----------|-----------|------------|
| Media | Mucho scaffold de plantilla sin usar (CRUD de usuario, `jsonplaceholder.client`) | `application-core/*`, `infraestructure/*` | Eliminar lo no usado; dejar solo el flujo de prioridad |
| Baja | Nombre del paquete es la plantilla `ms-arquitecturabase-nestjs` | `package.json` | Renombrar a `ticket-priority-bl` |

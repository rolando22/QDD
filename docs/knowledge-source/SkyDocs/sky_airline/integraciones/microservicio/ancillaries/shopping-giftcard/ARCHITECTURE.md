# shopping-giftcard
> Versión: (ms) | Última actualización: 07-07-2026

Repositorio del dominio ancillaries pensado para la **compra de gift cards**, pero
en su estado actual es **mayormente scaffold** de la plantilla base
(`ms-arquitecturabase-nestjs`): expone un CRUD de "user" + `jsonplaceholder` de
ejemplo, con `tariff.interactor` como único indicio de funcionalidad propia.
Documentado según su estado real.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Posición en el sistema

- **Dominio**: `integraciones/microservicio/ancillaries`
- **Propósito previsto**: compra de gift cards (por nombre)
- **Estado**: scaffold de plantilla + `tariff.interactor`; sin integración real visible

---

## Stack

- Runtime: Node.js + NestJS (Clean Architecture — `src/microservice/`)
- Base de datos: MongoDB (Mongoose) configurado
- Auth: `@skyairline/lib-auth`
- Puerto contenedor: 3000

---

## Estado actual (scaffold)

| Aspecto | Detalle |
|---------|---------|
| Controllers | `user` (CRUD `v1/user`), `home` |
| Interactors | `register`, `login`, `validate`, `create-user`, `get-user`, `delete-user`, `get-api-user`, `tariff` (todos de plantilla salvo tariff) |
| Clientes | `jsonplaceholder.client` (ejemplo) |
| Funcionalidad gift card | ❌ No implementada |

---

## Setup local

```bash
npm install
npm run start:dev
npm test
```

---

## Problemas detectados

| Prioridad | Problema | Sugerencia |
|-----------|----------|------------|
| Alta | Repo en estado de plantilla; el nombre sugiere compra de gift cards pero el código es el scaffold base | Confirmar con el equipo si está vivo o es placeholder; implementar o archivar |
| Baja | `jsonplaceholder.client` + package name `ms-arquitecturabase-nestjs` | Limpiar scaffold |

---

## Notas especiales

- Mismo patrón scaffold que `translate-bl`, `ticket-priority-bl`, `tariff-anc-ms` (plantilla sin migrar). La funcionalidad real de gift cards vive en [`wallet-giftcard-ms`](../../mdp/wallet-giftcard-ms/ARCHITECTURE.md).

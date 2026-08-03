# promocode-anc-bl
> Versión: (bl) | Última actualización: 07-07-2026

Repositorio del dominio ancillaries pensado para **promocodes de servicios (ancillaries)**, pero en su estado actual es
**mayormente scaffold** de la plantilla base (`ms-arquitecturabase-nestjs`): CRUD de
"user" + `jsonplaceholder` de ejemplo. Documentado según su estado real.

---

## Trazabilidad del documento

- **Generado con**: `sky-map-subsystem`
- **Skill version**: `1.2.0`
- **LLM**: `claude-opus-4-8`

---

## Estado actual (scaffold)

| Aspecto | Detalle |
|---------|---------|
| Controllers | `promocode`/`home` + `user` (CRUD, plantilla) |
| Interactors | `register`, `login`, `validate`, `get-user`, `create-user`, `get-api-user` (todos de plantilla) |
| Clientes | `jsonplaceholder.client` (ejemplo) |
| Funcionalidad real | ❌ No implementada (o mínima) |

Endpoint declarado: `v1/promocode/anc`.

---

## Setup local

```bash
npm install && npm run start:dev
```

---

## Problemas detectados

| Prioridad | Problema | Sugerencia |
|-----------|----------|------------|
| Alta | Repo en estado de plantilla; el nombre sugiere "promocodes de servicios (ancillaries)" pero el código es scaffold base | Confirmar si está vivo; implementar o archivar |

---

## Notas especiales

- Mismo patrón scaffold que `translate-bl`, `ticket-priority-bl`, `tariff-anc-ms`, `shopping-giftcard`. La funcionalidad de promocodes real vive en `incentives-engine`.
